import os
import psycopg
from dotenv import load_dotenv

from utils.cem import (
    calculate_points,
    get_eligible_swimmers,
    build_positions_table
)

load_dotenv()


def main():
    stroke = "BREAST"
    gender = "M"
    min_distances = 2
    season = os.getenv("SEASON")

    # Connect to the database
    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:

        # Step 1
        swimmers = get_eligible_swimmers(
            conn,
            stroke,
            gender,
            min_distances,
            season
        )

    # Step 2
    df = build_positions_table(swimmers)

    # Step 3: Calculate points and sort
    df = calculate_points(df)

    print(df.to_string(index=False))

if __name__ == "__main__":
    main()