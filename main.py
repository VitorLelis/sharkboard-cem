import os
import psycopg
from dotenv import load_dotenv

from utils.cem import (
    make_frame,
    calculate_complete,
    calculate_general_club_ranking
)

load_dotenv()


def main():
    season = os.getenv("SEASON")
    club = os.getenv("CLUB")

    # Connect to the database
    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:

        male_back = make_frame(conn,"BACK","M",2,season)
        male_breast = make_frame(conn,"BREAST","M",2,season)
        male_fly = make_frame(conn,"FLY","M",2,season)
        male_free = make_frame(conn,"FREE","M",3,season)
        male_medley = make_frame(conn,"MEDLEY","M",2,season)

        female_back = make_frame(conn,"BACK","F",2,season)
        female_breast = make_frame(conn,"BREAST","F",2,season)
        female_fly = make_frame(conn,"FLY","F",2,season)
        female_free = make_frame(conn,"FREE","F",3,season)
        female_medley = make_frame(conn,"MEDLEY","F",2,season)

    male_complete = calculate_complete(
        male_free,
        male_back,
        male_breast,
        male_fly,
        male_medley
    )

    female_complete = calculate_complete(
        female_free,
        female_back,
        female_breast,
        female_fly,
        female_medley
    )

    club_rank = calculate_general_club_ranking([
        male_free,
        male_back,
        male_breast,
        male_fly,
        male_medley,
        female_free,
        female_back,
        female_breast,
        female_fly,
        female_medley,
        male_complete,
        female_complete
    ])

    print(club_rank)

if __name__ == "__main__":
    main()