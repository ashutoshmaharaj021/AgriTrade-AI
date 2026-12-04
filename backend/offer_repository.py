import json

from backend.database import get_connection, initialize_database
from backend.data_models import OfferInput


def save_offer(offer: OfferInput):
    """Persist one validated offer. Duplicate IDs are rejected."""
    initialize_database()

    offer_data = json.dumps(offer.model_dump(mode="json"))

    try:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO offers (offer_id, offer_data)
                VALUES (?, ?)
                """,
                (offer.offer_id, offer_data),
            )
            connection.commit()
    except Exception as error:
        # Give the UI a clear message for duplicate IDs.
        if "UNIQUE constraint failed" in str(error):
            raise ValueError(
                f"An offer with ID '{offer.offer_id}' already exists. "
                "Please use a different Offer ID."
            ) from error
        raise


def load_offers():
    """Load saved offers in the order they were added."""
    initialize_database()

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT offer_data
            FROM offers
            ORDER BY created_at ASC, rowid ASC
            """
        ).fetchall()

    offers = []
    for row in rows:
        offer_data = json.loads(row["offer_data"])
        offers.append(OfferInput.model_validate(offer_data))

    return offers


def delete_offer(offer_id: str):
    """Delete one offer by its unique ID."""
    initialize_database()

    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM offers WHERE offer_id = ?",
            (offer_id,),
        )
        connection.commit()
        return cursor.rowcount > 0


def clear_all_offers():
    """Delete all saved offers."""
    initialize_database()

    with get_connection() as connection:
        connection.execute("DELETE FROM offers")
        connection.commit()
