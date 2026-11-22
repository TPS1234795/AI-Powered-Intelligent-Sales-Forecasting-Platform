
from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    DateTime,
    ForeignKey,
    JSON
)
from sqlalchemy.orm import relationship

from database import Base


STAGES = [
    "New",
    "Contacted",
    "Qualified",
    "Proposal",
    "Negotiation",
    "Closed Won",
    "Closed Lost"
]

CAMPAIGN_STATUSES = [
    "Draft",
    "Sent",
    "Opened",
    "Clicked",
    "Replied",
    "Bounced"
]

EVENT_TYPES = [
    "sent",
    "opened",
    "clicked",
    "replied",
    "bounced"
]


# --------------------------------------------------
# LEAD MODEL
# --------------------------------------------------

class Lead(Base):
    __tablename__ = "leads"

    lead_id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(200), nullable=False, index=True)
    industry = Column(String(120))
    contact_name = Column(String(120))
    contact_title = Column(String(120))
    email = Column(String(200))
    phone = Column(String(50))
    website = Column(String(200))
    company_size = Column(String(50))
    annual_revenue = Column(String(60))
    location = Column(String(120))
    funding_stage = Column(String(50))
    tech_stack = Column(JSON, default=list)
    notes = Column(Text)
    lead_status = Column(String(30), default="New", index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    insights = relationship(
        "CompanyInsight",
        back_populates="lead",
        cascade="all, delete-orphan",
        order_by="CompanyInsight.insight_id.desc()"
    )

    scores = relationship(
        "LeadScore",
        back_populates="lead",
        cascade="all, delete-orphan",
        order_by="LeadScore.score_id.desc()"
    )

    campaigns = relationship(
        "OutreachCampaign",
        back_populates="lead",
        cascade="all, delete-orphan",
        order_by="OutreachCampaign.campaign_id.desc()"
    )

    events = relationship(
        "EngagementEvent",
        back_populates="lead",
        cascade="all, delete-orphan",
        order_by="EngagementEvent.event_id"
    )

    @property
    def latest_score(self):
        return self.scores[0].lead_score if self.scores else None

    @property
    def latest_priority(self):
        return self.scores[0].priority_level if self.scores else None

    @property
    def latest_qualification(self):
        return (
            self.scores[0].qualification_status
            if self.scores else None
        )



# COMPANY INSIGHT MODEL


class CompanyInsight(Base):
    __tablename__ = "company_insights"

    insight_id = Column(Integer, primary_key=True)

    lead_id = Column(
        Integer,
        ForeignKey("leads.lead_id"),
        nullable=False,
        index=True
    )

    business_needs = Column(JSON, default=list)
    opportunities = Column(JSON, default=list)
    industry_analysis = Column(Text)
    highlights = Column(JSON, default=list)
    source = Column(String(20), default="rules")
    generated_at = Column(DateTime, default=datetime.utcnow)

    lead = relationship(
        "Lead",
        back_populates="insights"
    )


 
# LEAD SCORING MODEL
 
class LeadScore(Base):
    __tablename__ = "lead_scores"

    score_id = Column(Integer, primary_key=True)

    lead_id = Column(
        Integer,
        ForeignKey("leads.lead_id"),
        nullable=False,
        index=True
    )

    lead_score = Column(Integer, nullable=False)
    conversion_probability = Column(Float, nullable=False)
    priority_level = Column(String(10))
    factors = Column(JSON, default=list)
    generated_at = Column(DateTime, default=datetime.utcnow)

    # Milestone 2 additional fields
    qualification_status = Column(String(30))
    scoring_method = Column(String(20))
    ml_probability = Column(Float)
    model_version = Column(String(40))
    model_drivers = Column(JSON)

    lead = relationship(
        "Lead",
        back_populates="scores"
    )


# --------------------------------------------------
# OUTREACH CAMPAIGN MODEL
# --------------------------------------------------

class OutreachCampaign(Base):
    __tablename__ = "outreach_campaigns"

    campaign_id = Column(Integer, primary_key=True)

    lead_id = Column(
        Integer,
        ForeignKey("leads.lead_id"),
        nullable=False,
        index=True
    )

    channel = Column(String(20), default="email")
    email_subject = Column(String(300))
    email_content = Column(Text, nullable=False)
    alt_subjects = Column(JSON, default=list)
    tone = Column(String(20))
    goal = Column(String(30))
    source = Column(String(20), default="template")
    quality = Column(JSON, default=dict)
    campaign_status = Column(
        String(20),
        default="Draft",
        index=True
    )

    delivery = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)
    sent_at = Column(DateTime)
    opened_at = Column(DateTime)
    clicked_at = Column(DateTime)
    replied_at = Column(DateTime)

    lead = relationship(
        "Lead",
        back_populates="campaigns"
    )

    events = relationship(
        "EngagementEvent",
        back_populates="campaign",
        cascade="all, delete-orphan",
        order_by="EngagementEvent.event_id"
    )


# --------------------------------------------------
# ENGAGEMENT EVENT MODEL
# --------------------------------------------------

class EngagementEvent(Base):
    __tablename__ = "engagement_events"

    event_id = Column(Integer, primary_key=True)

    lead_id = Column(
        Integer,
        ForeignKey("leads.lead_id"),
        nullable=False,
        index=True
    )

    campaign_id = Column(
        Integer,
        ForeignKey("outreach_campaigns.campaign_id"),
        index=True
    )

    event_type = Column(String(20), nullable=False)
    occurred_at = Column(DateTime, default=datetime.utcnow)

    lead = relationship(
        "Lead",
        back_populates="events"
    )

    campaign = relationship(
        "OutreachCampaign",
        back_populates="events"
    )
