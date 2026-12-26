
from datetime import datetime
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    Image
)

def truncate_text(value, max_length=22):
    """Truncate long text and add ellipsis."""
    value = str(value)

    if len(value) > max_length:
        return value[:max_length - 3] + "..."

    return value


def hex_to_color(hex_color):
    """Convert a HEX color string into a ReportLab color."""
    return colors.HexColor(hex_color)


def get_ranking_title(stroke):
    """Return the Portuguese title for a ranking page."""

    stroke_names = {
        "FREE": "Livres",
        "BACK": "Costas",
        "BREAST": "Bruços",
        "FLY": "Mariposa",
        "MEDLEY": "Estilos",
        "COMPLETE": "Nadador Completo"
    }

    return f"Circuito {stroke_names[stroke]}"



def create_cover(season, logo_path, styles):
    elements = []

    # Optional logo
    if logo_path and os.path.isfile(logo_path):
        try:
            logo = Image(logo_path)

            # Keep the original proportions and limit the logo size
            logo._restrictSize(50 * mm, 35 * mm)

            # Center the logo
            logo.hAlign = "CENTER"

            elements.append(logo)
            elements.append(Spacer(1, 15 * mm))

        except Exception:
            pass


    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=30,
        leading=36,
        alignment=TA_CENTER
    )

    date_style = ParagraphStyle(
        "CoverDate",
        parent=styles["Normal"],
        fontSize=12,
        alignment=TA_CENTER
    )

    footer_style = ParagraphStyle(
        "CoverFooter",
        parent=styles["Normal"],
        fontSize=9,
        alignment=TA_CENTER
    )

    elements.append(
        Paragraph(f"CEM REPORT {season}", title_style)
    )

    elements.append(Spacer(1, 10 * mm))

    generated_date = datetime.now().strftime("%d-%m-%Y")

    elements.append(
        Paragraph(
            f"Generated on {generated_date}",
            date_style
        )
    )

    elements.append(Spacer(1, 75 * mm))

    footer = (
        'Made by '
        f'<link href="https://github.com/VitorLelis" color="#302578">Vitor Lelis</link>'
        ' | Data provided by '
        f'<link href="https://github.com/VitorLelis/sharkboard" color="#302578">'
        'Sharkboard</link>'
    )

    elements.append(
        Paragraph(footer, footer_style)
    )

    elements.append(PageBreak())

    return elements


def create_ranking_page(
    stroke,
    gender,
    df,
    club_name,
    color_primary,
    color_secondary
):
    """Create one individual ranking page."""

    elements = []

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
    "RankingTitle",
    fontName="Helvetica-Bold",
    fontSize=27,
    leading=32,
    alignment=TA_LEFT,
    textColor=hex_to_color(color_primary),
    spaceAfter=2
)

    subtitle_style = ParagraphStyle(
        "RankingSubtitle",
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=23,
        alignment=TA_LEFT,
        textColor=hex_to_color(color_secondary),
        spaceAfter=12 * mm
    )

    title = get_ranking_title(stroke)

    gender_names = {
        "M": "Masculino",
        "F": "Feminino"
    }
    
    elements.append(
        Paragraph(title, title_style)
    )
    
    elements.append(
        Paragraph(gender_names[gender], subtitle_style)
    )

    # Columns to display
    display_columns = [
        "Rank", "Name", "Club",
        "1º", "2º", "3º", "4º",
        "5º", "6º", "7º", "8º",
        "Points"
    ]

    table_df = df[display_columns].copy()

    data = [display_columns]

    for _, row in table_df.iterrows():
        data.append([
            truncate_text(row[column], 30)
            if column == "Club"
            else str(row[column])
            for column in display_columns
        ])

    # Table dimensions
    col_widths = [
    15 * mm,  # Rank
    55 * mm,  # Name
    65 * mm,  # Club
    15 * mm,  # 1st
    15 * mm,  # 2nd
    15 * mm,  # 3rd
    15 * mm,  # 4th
    15 * mm,  # 5th
    15 * mm,  # 6th
    15 * mm,  # 7th
    15 * mm,  # 8th
    20 * mm   # Points
]

    table = Table(
        data,
        colWidths=col_widths,
        repeatRows=1
    )

    primary = hex_to_color(color_primary)
    secondary = hex_to_color(color_secondary)

    table_style = [
    ("BACKGROUND", (0, 0), (-1, 0), primary),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, 0), 12),

    ("FONTNAME", (0, 1), (-1, -1), "Helvetica-Bold"),
    ("FONTSIZE", (0, 1), (-1, -1), 11),

    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ("ALIGN", (1, 1), (2, -1), "LEFT"),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ("TOPPADDING", (0, 0), (-1, -1), 10),

    ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ("RIGHTPADDING", (0, 0), (-1, -1), 5),

    ("LINEBELOW", (0, 0), (-1, 0), 1, colors.white),
    ("LINEBELOW", (0, 1), (-1, -1), 0.3, colors.lightgrey),
]

    normalized_club = str(club_name).strip().casefold()

    # Highlight athletes
    for index, (_, row) in enumerate(table_df.iterrows(), start=1):

        athlete_club = str(row["Club"]).strip().casefold()

        if athlete_club == normalized_club:
            row_color = primary

        elif row["Rank"] <= 10:
            row_color = secondary

        else:
            continue

        table_style.append(
            ("TEXTCOLOR", (0, index), (-1, index), row_color)
        )

    table.setStyle(TableStyle(table_style))

    elements.append(table)
    elements.append(PageBreak())

    return elements


def create_club_ranking_page(
    df,
    club_name,
    color_primary,
    color_secondary
):
    """Create the general club ranking page."""

    elements = []

    styles = getSampleStyleSheet()

    
    title_style = ParagraphStyle(
        "ClubRankingTitle",
        fontName="Helvetica-Bold",
        fontSize=27,
        leading=32,
        alignment=TA_LEFT,
        textColor=hex_to_color(color_primary),
        spaceAfter=2
    )

    subtitle_style = ParagraphStyle(
        "ClubRankingSubtitle",
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=23,
        alignment=TA_LEFT,
        textColor=hex_to_color(color_secondary),
        spaceAfter=12 * mm
    )

    elements.append(
        Paragraph("Classificação geral", title_style)
    )

    elements.append(
        Paragraph("Pontuação dos clubes", subtitle_style)
    )

    display_columns = ["Rank", "Club", "Points"]

    table_df = df[display_columns].copy()

    data = [display_columns]

    for _, row in table_df.iterrows():
        data.append([
            truncate_text(row[column], 40)
            if column == "Club"
            else str(row[column])
            for column in display_columns
        ])

    table = Table(
        data,
        colWidths=[
            30 * mm,
            120 * mm,
            40 * mm
        ],
        repeatRows=1
    )

    primary = hex_to_color(color_primary)
    secondary = hex_to_color(color_secondary)
    
    table_style = [
        ("BACKGROUND", (0, 0), (-1, 0), primary),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 14),
        ("FONTSIZE", (0, 1), (-1, -1), 13),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("ALIGN", (1, 1), (1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.lightgrey),
    ]

    normalized_club = str(club_name).strip().casefold()

    for index, (_, row) in enumerate(table_df.iterrows(), start=1):

        row_club = str(row["Club"]).strip().casefold()

        if row_club == normalized_club:
            row_color = primary

        elif row["Rank"] <= 8:
            row_color = secondary

        else:
            continue

        table_style.append(
            ("TEXTCOLOR", (0, index), (-1, index), row_color)
        )

    table.setStyle(TableStyle(table_style))

    elements.append(table)

    return elements


def create_cem_report(
    season,
    ranking_pages,
    club_ranking,
    club_name,
    color_primary,
    color_secondary,
    logo=None,
    filename="CEM_Report.pdf"
):
    """
    Generate the complete CEM PDF report.

    ranking_pages must contain tuples:
    (stroke, gender, dataframe)
    """

    doc = SimpleDocTemplate(
        filename,
        pagesize=landscape(A4),
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    styles = getSampleStyleSheet()

    elements = []

    # Cover
    elements.extend(
        create_cover(
            season,
            logo,
            styles
        )
    )

    # Individual rankings
    for stroke, gender, df in ranking_pages:

        elements.extend(
            create_ranking_page(
                stroke=stroke,
                gender=gender,
                df=df,
                club_name=club_name,
                color_primary=color_primary,
                color_secondary=color_secondary
            )
        )

    # General club ranking
    elements.extend(
        create_club_ranking_page(
            df=club_ranking,
            club_name=club_name,
            color_primary=color_primary,
            color_secondary=color_secondary
        )
    )

    doc.build(elements)
