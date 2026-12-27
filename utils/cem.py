import pandas as pd
from collections import Counter


def get_eligible_swimmers(
    conn,
    stroke,
    gender,
    min_distances,
    season
):
    query = """
        SELECT
            s.id,
            s.name,
            s.club,
            ARRAY_AGG(r.position) AS positions
        FROM swimmers s
        JOIN results r ON r.swimmer_id = s.id
        JOIN meets m ON m.id = r.meet_id
        JOIN events e ON e.id = r.event_id
        WHERE
            m.tag = 'CEM'
            AND r.from_relay = false
            AND m.season = %s
            AND e.stroke = %s
            AND s.gender = %s
        GROUP BY
            s.id, s.name, s.club
        HAVING
            COUNT(DISTINCT e.distance) >= %s
    """

    with conn.cursor() as cur:
        cur.execute(query, (
            season,
            stroke,
            gender,
            min_distances
        ))

        rows = cur.fetchall()

    return [
        {
            "id": row[0],
            "name": row[1],
            "club": row[2],
            "positions": row[3]
        }
        for row in rows
    ]


def build_positions_table(swimmers):

    position_labels = {
        1: "1º",
        2: "2º",
        3: "3º",
        4: "4º",
        5: "5º",
        6: "6º",
        7: "7º",
        8: "8º"
    }

    rows = []

    for swimmer in swimmers:
        positions_count = Counter(swimmer["positions"])

        row = {
            "id": swimmer["id"],
            "Name": swimmer["name"],
            "Club": swimmer["club"]
        }

        for position, label in position_labels.items():
            row[label] = positions_count[position]

        rows.append(row)

    columns = [
        "id", "Name", "Club",
        *position_labels.values()
    ]

    return pd.DataFrame(rows, columns=columns)



def calculate_points(df):
    """
    Calculate points and ranking.

    Ranking criteria:
    1. Total points (descending).
    2. Number of 1st places (descending).
    3. Number of 2nd places (descending).
    ...
    8. Number of 8th places (descending).

    Swimmers with identical results share the same rank.
    """

    points_per_position = {
        "1º": 10,
        "2º": 8,
        "3º": 6,
        "4º": 5,
        "5º": 4,
        "6º": 3,
        "7º": 2,
        "8º": 1
    }

    df = df.copy()

    # Calculate total points
    df["Points"] = sum(
        df[position] * points
        for position, points in points_per_position.items()
    )

    # Sort by points and tie-break positions
    sort_columns = [
        "Points",
        "1º",
        "2º",
        "3º",
        "4º",
        "5º",
        "6º",
        "7º",
        "8º"
    ]

    df = df.sort_values(
        by=sort_columns,
        ascending=[False] * len(sort_columns)
    ).reset_index(drop=True)

    # Calculate ranking (identical scores and positions share rank)
    df["Rank"] = (
        df[sort_columns]
        .apply(tuple, axis=1)
        .ne(df[sort_columns].apply(tuple, axis=1).shift())
        .cumsum()
    )

    return df

def make_frame(
    conn,
    stroke,
    gender,
    min_distances,
    season
):
    swimmers = get_eligible_swimmers(
                conn,
                stroke,
                gender,
                min_distances,
                season
            )
    df = build_positions_table(swimmers)
    df = calculate_points(df)

    return df


def calculate_complete(
    freestyle,
    backstroke,
    breaststroke,
    butterfly,
    im
):
    """
    Generate a Complete classification from 5 style DataFrames.

    Only swimmers present in all 5 styles qualify.
    All positions are combined before calculating points.
    """

    frames = [
        freestyle,
        backstroke,
        breaststroke,
        butterfly,
        im
    ]

    # Find swimmers present in all 5 styles
    common_ids = set(frames[0]["id"])

    for df in frames[1:]:
        common_ids.intersection_update(set(df["id"]))

    # Create lookup dictionaries
    lookups = [
        df.set_index("id").to_dict("index")
        for df in frames
    ]

    complete_swimmers = []

    for swimmer_id in common_ids:

        swimmer = lookups[0][swimmer_id]

        # Combine positions from all 5 styles
        all_positions = []

        for lookup in lookups:
            all_positions.extend(
                lookup[swimmer_id]["positions"]
            )

        complete_swimmers.append({
            "id": swimmer_id,
            "name": swimmer["Name"],
            "club": swimmer["Club"],
            "positions": all_positions
        })

    # Build table and calculate points/ranking
    df = build_positions_table(complete_swimmers)

    return calculate_points(df)


def calculate_general_club_ranking(all_rankings):
    """
    Calculate the general club ranking by summing the points
    of the top 10 swimmers from each ranking.
    
    all_rankings: list of 12 DataFrames
    """

    top_swimmers = pd.concat(
        [
            df.loc[df["Rank"] <= 10, ["Club", "Points"]]
            for df in all_rankings
        ],
        ignore_index=True
    )

    club_ranking = (
        top_swimmers
        .groupby("Club", as_index=False)["Points"]
        .sum()
        .sort_values("Points", ascending=False)
        .reset_index(drop=True)
    )

    club_ranking["Points"] = club_ranking["Points"] / 2

    club_ranking["Rank"] = (
        club_ranking["Points"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    return club_ranking[["Rank", "Club", "Points"]]
