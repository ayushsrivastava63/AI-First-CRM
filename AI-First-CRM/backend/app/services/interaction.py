from datetime import datetime
from sqlalchemy.orm import Session
from app.models.interaction import Interaction, Material, Sample, InteractionType, Sentiment
from app.schemas.interaction import InteractionCreate, InteractionResponse


def create_interaction(db: Session, data: InteractionCreate) -> Interaction:
    """Save a finalized interaction form to the database."""

    # Parse date/time strings
    parsed_date = None
    if data.date:
        try:
            parsed_date = datetime.strptime(data.date, "%Y-%m-%d").date()
        except ValueError:
            parsed_date = datetime.today().date()

    parsed_time = None
    if data.time:
        try:
            parsed_time = datetime.strptime(data.time, "%H:%M").time()
        except ValueError:
            parsed_time = datetime.now().time()

    # Map string to enum
    interaction_type = InteractionType.MEETING
    for it in InteractionType:
        if it.value.lower() == (data.interaction_type or "").lower():
            interaction_type = it
            break

    sentiment = Sentiment.NEUTRAL
    for s in Sentiment:
        if s.value.lower() == (data.sentiment or "").lower():
            sentiment = s
            break

    interaction = Interaction(
        hcp_name=data.hcp_name,
        interaction_type=interaction_type,
        date=parsed_date,
        time=parsed_time,
        attendees=data.attendees or [],
        topics_discussed=data.topics_discussed or "",
        sentiment=sentiment,
        outcomes=data.outcomes or "",
        follow_up_actions=data.follow_up_actions or "",
    )
    db.add(interaction)
    db.flush()  # get the interaction.id

    # Add materials
    for mat_name in (data.materials or []):
        db.add(Material(interaction_id=interaction.id, material_name=mat_name))

    # Add samples
    for samp_name in (data.samples or []):
        db.add(Sample(interaction_id=interaction.id, sample_name=samp_name))

    db.commit()
    db.refresh(interaction)
    return interaction


def get_interaction(db: Session, interaction_id: int) -> Interaction | None:
    """Fetch a single interaction by ID, with materials & samples."""
    return db.query(Interaction).filter(Interaction.id == interaction_id).first()


def interaction_to_response(interaction: Interaction) -> InteractionResponse:
    """Convert an ORM Interaction to a response schema."""
    return InteractionResponse(
        id=interaction.id,
        hcp_name=interaction.hcp_name,
        interaction_type=interaction.interaction_type.value if interaction.interaction_type else "Meeting",
        date=interaction.date.isoformat() if interaction.date else None,
        time=interaction.time.strftime("%H:%M") if interaction.time else None,
        attendees=interaction.attendees or [],
        topics_discussed=interaction.topics_discussed or "",
        sentiment=interaction.sentiment.value if interaction.sentiment else "Neutral",
        outcomes=interaction.outcomes or "",
        follow_up_actions=interaction.follow_up_actions or "",
        materials=[{"id": m.id, "material_name": m.material_name} for m in interaction.materials],
        samples=[{"id": s.id, "sample_name": s.sample_name} for s in interaction.samples],
    )
