from datetime import timedelta

import numpy as np
import pandas as pd
import streamlit as st
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.figure import Figure
from matplotlib.patches import Polygon, Rectangle
from src.Constants import *
from src.data.CleanData import *
from src.prediction.MatchupPrediction import predict_zone
from src.data.RetreiveStatcastData import findPlayerId, getBatterData, getPitcherData
from src.prediction.PitcherHistory import build_evaluation_pitcher_history

TARGET = "estimated_slg_using_speedangle"
WEIGHTS = {
    "release_speed": RELEASE_SPEED_WEIGHT,
    "release_pos_x": RELEASE_POS_X_WEIGHT,
    "release_pos_z": RELEASE_POS_Z_WEIGHT,
    "pfx_x": MOVEMENT_X_WEIGHT,
    "pfx_z": MOVEMENT_Z_WEIGHT,
    "effective_speed": EFFECTIVE_SPEED_WEIGHT,
    "release_spin_rate": SPIN_RATE_WEIGHT,
    "release_extension": RELEASE_EXTENSION_WEIGHT,
}

@st.cache_resource
def load_matchup_data(hitter_path, data_version):
    history = pd.read_csv(hitter_path)
    complete = np.isfinite(history[[*WEIGHTS, TARGET]]).all(axis=1)
    valid = complete & history["pitch_type"].notna() & history["p_throws"].isin(["L", "R"])
    cases_by_zone = {}
    for key, rows in history.loc[valid].groupby(["player_id", "zone"]):
        cases_by_zone[key] = list(rows.itertuples(index=False))
    profiles, deviations = build_evaluation_pitcher_history()
    return cases_by_zone, profiles, deviations

@st.cache_resource
def load_searched_player(first_name, last_name, role):
    player_id = findPlayerId(first_name, last_name)
    start, end = WINDOWS["training"]
    windows = (
        (PREVIOUS_SEASON_START, PREVIOUS_SEASON_END),
        (start, end - timedelta(days=1)),
    )
    retrieve = getBatterData if role == "hitter" else getPitcherData
    frames = []
    for window_start, window_end in windows:
        rows = retrieve(window_start.isoformat(), window_end.isoformat(), player_id)
        if not rows.empty:
            frames.append(rows)

    if not frames:
        raise ValueError(f"No historical {role} pitches found for {first_name} {last_name}.")

    history = pd.concat(frames, ignore_index=True)
    # Keep the same feature and event rules as the local data.
    complete = np.isfinite(history[list(WEIGHTS)]).all(axis=1)
    valid = complete & history["pitch_type"].notna() & history["p_throws"].isin(["L", "R"])
    history = history.loc[valid].copy()
    if role == "pitcher":
        return createWeightedAveragePitches(history)

    history = setMissingExpectedSlugToZero(removeRowsWithoutEvents(history).copy())
    cases = {}
    for zone, rows in history.groupby("zone"):
        cases[zone] = list(rows.itertuples(index=False))
    return cases


def draw_strike_zone(predictions, hitter, pitch_type):
    figure = Figure(figsize=(5.5, 6), facecolor="white")
    axes = figure.subplots()
    axes.set_title(
        f"Hitter {hitter}\nPredicted xSLG · {pitch_type}",
        fontfamily="serif", fontsize=15, pad=14,
    )
    colors = LinearSegmentedColormap.from_list(
        "xslg", ["#345DA7", "#F3F4F6", "#D91D28"]
    )
    scale = Normalize(vmin=0.15, vmax=0.65, clip=True)

    # Draw the four outer quadrants first so the inner grid sits on top.
    regions = [
        (11, -1, 1.5, 2.5, 2.5, -0.15, 3.55),
        (12, 1.5, 1.5, 2.5, 2.5, 3.15, 3.55),
        (13, -1, -1, 2.5, 2.5, -0.15, -0.55),
        (14, 1.5, -1, 2.5, 2.5, 3.15, -0.55),
    ]
    for zone in range(1, 10):
        row, column = divmod(zone - 1, 3)
        regions.append((zone, column, 2 - row, 1, 1, column + 0.5, 2.5 - row))

    for zone, x, y, width, height, label_x, label_y in regions:
        prediction, count = predictions[zone]
        fill = colors(scale(prediction)) if count else (0.88, 0.89, 0.91)
        axes.add_patch(Rectangle(
            (x, y), width, height, facecolor=fill, edgecolor="#AEB7C4"
        ))
        lightness = 0.2126 * fill[0] + 0.7152 * fill[1] + 0.0722 * fill[2]
        label = f"{prediction:.3f}" if count else "—"
        axes.text(
            label_x, label_y, f"{label}\n{count} matches",
            ha="center", va="center", fontsize=8,
            color="white" if lightness < 0.48 else "#172033",
        )

    axes.add_patch(Polygon(
        [(0.25, -1.25), (2.75, -1.25), (3, -1.55),
         (1.5, -1.85), (0, -1.55)],
        facecolor="#F3F4F6", edgecolor="#172033",
    ))
    axes.set(xlim=(-1.1, 4.1), ylim=(-2, 4.1), aspect="equal")
    axes.axis("off")
    return figure


def main():
    st.title("Baseball Matchup Predictor")
    splits = CSV_FOLDER / "splits"
    hitter_path = splits / "hitters_training.csv"
    pitcher_path = splits / "opponent_pitchers_training.csv"
    # A new file modification time refreshes the cached history.
    try:
        data_version = (hitter_path.stat().st_mtime_ns, pitcher_path.stat().st_mtime_ns)
        cases, profiles, deviations = load_matchup_data(hitter_path, data_version)
    except OSError as error:
        st.error(f"Could not load the historical data. {error}")
        return
    hitters = sorted({hitter_id for hitter_id, _ in cases})
    pitchers = sorted({pitcher_id for pitcher_id, _ in profiles})
    if not hitters or not pitchers:
        st.warning("Historical data must include hitters and pitcher profiles.")
        return
    with st.form("player_search"):
        hitter_first = st.text_input("Hitter first name")
        hitter_last = st.text_input("Hitter last name")
        pitcher_first = st.text_input("Pitcher first name")
        pitcher_last = st.text_input("Pitcher last name")
        search = st.form_submit_button("Search Statcast")

    if search:
        st.session_state.pop("searched_matchup", None)
        names = tuple(name.strip() for name in (
            hitter_first, hitter_last, pitcher_first, pitcher_last
        ))
        if not all(names):
            st.error("Enter the first and last names of both players.")
        else:
            try:
                with st.spinner("Downloading Statcast history..."):
                    cases_by_zone = load_searched_player(*names[:2], "hitter")
                    averages = load_searched_player(*names[2:], "pitcher")
                selected_pitcher_profiles = {}
                for _, profile in averages.iterrows():
                    if profile.pitch_type in deviations[profile.p_throws].index:
                        selected_pitcher_profiles[profile.pitch_type] = profile
                if not cases_by_zone or not selected_pitcher_profiles:
                    raise ValueError("The matchup has insufficient usable pitch history.")
                st.session_state["searched_matchup"] = (
                    " ".join(names[:2]), cases_by_zone, selected_pitcher_profiles
                )
                st.session_state["searched_pitcher"] = " ".join(names[2:])
            except Exception as error:
                st.error(f"Could not load the matchup. {error}")

    if "searched_matchup" in st.session_state and st.button("Use local players"):
        del st.session_state["searched_matchup"]
        st.session_state.pop("searched_pitcher", None)

    if "searched_matchup" in st.session_state:
        hitter, cases_by_zone, selected_pitcher_profiles = st.session_state["searched_matchup"]
        st.caption(f"{hitter} vs. {st.session_state['searched_pitcher']}")
    else:
        hitter = st.selectbox("Hitter ID", hitters)
        pitcher = st.selectbox("Pitcher ID", pitchers)
        cases_by_zone = {}
        for (hitter_id, zone), zone_cases in cases.items():
            if hitter_id == hitter:
                cases_by_zone[zone] = zone_cases
        selected_pitcher_profiles = {
            pitch_type: profile
            for (pitcher_id, pitch_type), profile in profiles.items()
            if pitcher_id == pitcher
        }

    pitch_types = sorted(selected_pitcher_profiles)
    all_types = "All pitch types"
    pitch_type = st.selectbox("Pitch type", [all_types, *pitch_types])
    if not st.button("Predict matchup", type="primary"):
        return
    selected_types = pitch_types if pitch_type == all_types else [pitch_type]
    selected_profiles = [selected_pitcher_profiles[kind] for kind in selected_types]
    predictions = {}
    for zone in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14):
        predictions[zone] = predict_zone(
            selected_profiles[0], cases_by_zone.get(zone, []),
            WEIGHTS, deviations, TARGET,
            additional_profiles=selected_profiles[1:],
        )

    st.pyplot(draw_strike_zone(predictions, hitter, pitch_type), width="content")
    st.caption("Blue indicates lower predicted xSLG, red higher, and gray no matches.")

if __name__ == "__main__":
    main()
