import os
import psycopg
from dotenv import load_dotenv

from utils.cem import (
    make_frame,
    calculate_complete,
    calculate_general_club_ranking
)

from utils.reporter import create_cem_report

load_dotenv()


def main():
    season = os.getenv("SEASON")
    club = os.getenv("CLUB")
    logo = os.getenv("LOGO_PATH", "").strip() or None

    color_primary = os.getenv("COLOR_PRIMARY")
    color_secondary = os.getenv("COLOR_SECONDARY")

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

    ranking_pages = [
        ("BACK", "F", female_back),
        ("BACK", "M", male_back),

        ("BREAST", "F", female_breast),
        ("BREAST", "M", male_breast),

        ("FLY", "F", female_fly),
        ("FLY", "M", male_fly),

        ("FREE", "F", female_free),
        ("FREE", "M", male_free),
        
        ("MEDLEY", "F", female_medley),
        ("MEDLEY", "M", male_medley),

        ("COMPLETE", "F", female_complete),
        ("COMPLETE", "M", male_complete)
    ]

    create_cem_report(
        season=season,
        ranking_pages=ranking_pages,
        club_ranking=club_rank,
        club_name=club,
        color_primary=color_primary,
        color_secondary=color_secondary,
        logo=logo,
        filename=f"CEM_Report.pdf"
    )

if __name__ == "__main__":
    main()