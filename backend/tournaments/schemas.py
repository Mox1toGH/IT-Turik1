from datetime import datetime
import re
from urllib.parse import urlsplit

from ninja import Schema
from pydantic import Field, JsonValue, field_validator

from backend.schemas import CalendarEventType, RoundStatus, TournamentStatus, UserRole


def _validate_github_repository_url(value):
    if value is None:
        return value
    try:
        parsed = urlsplit(value)
        valid_path = re.fullmatch(r'/[\w-]+/[\w-]+(?:/tree/[\w-]+)?/?', parsed.path)
        valid = (
            parsed.scheme == 'https'
            and parsed.hostname == 'github.com'
            and parsed.port is None
            and parsed.username is None
            and parsed.password is None
            and not parsed.query
            and not parsed.fragment
            and valid_path
        )
    except ValueError:
        valid = False
    if not valid:
        raise ValueError('Enter a GitHub repository URL in the format https://github.com/owner/repository.')
    return value

class CriterionResponse(Schema):
    id: str
    name: str
    description: str
    max_score: float

    @field_validator('description')
    @classmethod
    def validate_description(cls, value):
        if not value.strip():
            raise ValueError('Criterion description is required.')
        return value

class TeamSummaryResponse(Schema):
    id: int
    name: str
    is_public: bool

class TeamMemberResponse(Schema):
    id: int
    username: str
    email: str
    full_name: str
    role: UserRole
    avatar: str | None = None

class PublicTournamentTeamMemberResponse(Schema):
    id: int
    username: str
    full_name: str
    role: UserRole
    avatar: str | None = None

class RoundShortResponse(Schema):
    id: int
    name: str
    start_date: datetime
    end_date: datetime
    status: RoundStatus
    criteria: list[CriterionResponse]
    tournament: int

class TournamentResponse(Schema):
    id: int
    name: str
    description: str
    start_date: datetime
    end_date: datetime
    max_teams: int | None = None
    min_team_members: int | None = None
    banner: str | None = None
    status: TournamentStatus
    rounds: list[RoundShortResponse]
    registered_team: TeamSummaryResponse | None = None

class TournamentListResponse(Schema):
    data: list[TournamentResponse]
    total: int


class OrganizerTournamentOverviewItem(Schema):
    id: int
    name: str
    status: TournamentStatus
    registered_teams: int
    active_round_name: str | None = None
    active_round_id: int | None = None
    next_round_name: str | None = None
    next_deadline: datetime | None = None
    next_deadline_round: str | None = None
    next_deadline_round_id: int | None = None
    rounds_waiting_for_action: int


class OrganizerTournamentOverviewResponse(Schema):
    tournaments: list[OrganizerTournamentOverviewItem]
    total: int
    summary: dict[str, int]

class ActiveTournamentResponse(Schema):
    id: int
    name: str
    status: TournamentStatus
    start_date: datetime

class RoundBreakdownResponse(Schema):
    round_id: int
    round_name: str
    total_score: float
    average_score: float
    criteria_breakdown: dict[str, float]
    jury_breakdown: dict[str, float] | None = None

class ArchiveStandingResponse(Schema):
    rank: int
    team: TeamSummaryResponse
    total_score: float
    average_score: float
    criteria_breakdown: dict[str, float]
    jury_breakdown: dict[str, float] | None = None
    rounds_breakdown: list[RoundBreakdownResponse] | None = None
    snapshot_at: datetime

class TournamentArchiveListResponse(Schema):
    id: int
    name: str
    description: str
    start_date: datetime
    end_date: datetime
    finished_at: datetime | None = None
    status: TournamentStatus
    banner: str | None = None
    standings: list[ArchiveStandingResponse]

class TournamentArchiveDetailResponse(Schema):
    id: int
    name: str
    description: str
    start_date: datetime
    end_date: datetime
    finished_at: datetime | None = None
    status: TournamentStatus
    banner: str | None = None
    standings: list[ArchiveStandingResponse]
    rounds: list[RoundShortResponse]

class TournamentCreateRequest(Schema):
    name: str
    description: str
    start_date: datetime
    end_date: datetime
    max_teams: int | None = None
    min_team_members: int | None = None

class TournamentUpdateRequest(Schema):
    name: str | None = None
    description: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    max_teams: int | None = None
    min_team_members: int | None = None

class RoundResponse(Schema):
    id: int
    tournament: int
    name: str
    description: dict[str, JsonValue]
    tech_requirements: dict[str, JsonValue]
    must_have_requirements: dict[str, JsonValue]
    criteria: list[CriterionResponse]
    start_date: datetime
    end_date: datetime
    passing_count: int | None = None
    evaluation_criteria: str
    materials: list[JsonValue]
    status: RoundStatus

class RoundCreateRequest(Schema):
    name: str
    description: dict[str, JsonValue]
    tech_requirements: dict[str, JsonValue]
    must_have_requirements: dict[str, JsonValue]
    criteria: list[CriterionResponse]
    start_date: datetime
    end_date: datetime
    passing_count: int = Field(ge=1)
    evaluation_criteria: str = 'score'
    materials: list[JsonValue] = []

    @field_validator('name')
    @classmethod
    def validate_name(cls, value):
        if not value.strip():
            raise ValueError('Name is required.')
        return value

    @field_validator('description', 'tech_requirements', 'must_have_requirements')
    @classmethod
    def validate_rich_text(cls, value, info):
        def text_content(node):
            if isinstance(node, dict):
                own_text = node.get('text', '') if node.get('type') == 'text' else ''
                return own_text + ''.join(
                    text_content(child) for key, child in node.items() if key != 'text'
                )
            if isinstance(node, list):
                return ''.join(text_content(child) for child in node)
            return ''

        if len(' '.join(text_content(value).split())) < 10:
            field_label = info.field_name.replace('_', ' ').capitalize()
            raise ValueError(f'{field_label} must be at least 10 characters long.')
        return value

    @field_validator('criteria')
    @classmethod
    def validate_criteria(cls, value):
        if not value:
            raise ValueError('At least one criterion is required.')
        for index, criterion in enumerate(value):
            if not criterion.name.strip():
                raise ValueError(f'Criterion {index + 1} name is required.')
            if criterion.max_score < 1:
                raise ValueError(f'Criterion {index + 1} max score must be at least 1.')
        return value

class RoundUpdateRequest(Schema):
    name: str | None = None
    description: dict[str, JsonValue] | None = None
    tech_requirements: dict[str, JsonValue] | None = None
    must_have_requirements: dict[str, JsonValue] | None = None
    criteria: list[CriterionResponse] | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    passing_count: int | None = None
    evaluation_criteria: str | None = None
    materials: list[JsonValue] | None = None

class TeamRegistrationRequest(Schema):
    team_id: int

class TeamRegistrationResponse(Schema):
    id: int
    tournament: int
    team: int
    team_name: str
    is_active: bool
    is_disqualified: bool
    disqualification_reason: str | None = None
    created_at: datetime

class EligibleTeamResponse(Schema):
    id: int
    name: str
    members_count: int
    reason: str | None = None

class TournamentTeamResponse(Schema):
    id: int
    registration_id: int
    name: str
    members_count: int
    members: list[TeamMemberResponse | PublicTournamentTeamMemberResponse]
    is_public: bool
    is_active: bool
    is_disqualified: bool
    disqualification_reason: str | None = None

class TournamentExportParticipantResponse(Schema):
    id: int
    username: str
    full_name: str
    email: str
    role: UserRole
    phone: str
    city: str
    school_name: str
    gender: str
    school_grade: str
    benefits: list[str]
    benefits_other: str
    contact_discord: str
    contact_telegram: str
    discovery_source: list[str]
    date_joined: datetime
    avatar: str | None = None
    is_captain: bool

class TournamentExportTeamResponse(Schema):
    team_id: int
    registration_id: int
    name: str
    email: str
    organization: str
    age_category: str
    is_public: bool
    contact_telegram: str
    contact_discord: str
    is_active: bool
    is_disqualified: bool
    disqualification_reason: str | None = None
    registered_at: datetime
    participants: list[TournamentExportParticipantResponse]

class TournamentExportSummaryResponse(Schema):
    id: int
    name: str
    description: str
    status: TournamentStatus
    start_date: datetime
    end_date: datetime
    finished_at: datetime | None = None
    max_teams: int | None = None
    min_team_members: int | None = None
    created_at: datetime

class TournamentExportResponse(Schema):
    tournament: TournamentExportSummaryResponse
    teams: list[TournamentExportTeamResponse]

class JuryResponse(Schema):
    id: int
    username: str
    full_name: str
    role: UserRole

class ScoreResponse(Schema):
    criterion_id: str
    criterion_name: str
    score: int

class SubmissionEvaluationResponse(Schema):
    id: int
    scores: list[ScoreResponse]
    total_score: float
    final_score: float
    comment: str
    created_at: datetime

class SubmissionAssignmentResponse(Schema):
    id: int
    jury: JuryResponse
    evaluation: SubmissionEvaluationResponse | None = None
    created_at: datetime

class SubmissionResponse(Schema):
    id: int
    team: int
    round: int
    team_details: TeamSummaryResponse
    round_details: RoundShortResponse
    github_url: str
    demo_video_url: str
    demo_video_file: str | None = None
    live_demo_url: str
    description: str
    assignments: list[SubmissionAssignmentResponse]
    created_at: datetime
    updated_at: datetime

class OwnSubmissionResponse(Schema):
    id: int
    team: TeamSummaryResponse
    round: RoundShortResponse
    github_url: str
    demo_video_url: str
    demo_video_file: str | None = None
    live_demo_url: str
    description: str
    created_at: datetime
    updated_at: datetime

class SubmissionCreateRequest(Schema):
    round: int
    github_url: str
    demo_video_url: str = ''
    live_demo_url: str = ''
    description: str = ''

    @field_validator('github_url')
    @classmethod
    def validate_github_url(cls, value):
        return _validate_github_repository_url(value)

class SubmissionUpdateRequest(Schema):
    github_url: str | None = None
    demo_video_url: str | None = None
    live_demo_url: str | None = None
    description: str | None = None

    @field_validator('github_url')
    @classmethod
    def validate_github_url(cls, value):
        return _validate_github_repository_url(value)

class CurrentTaskResponse(Schema):
    id: int
    tournament_id: int
    tournament_name: str
    name: str
    task: dict[str, JsonValue]
    deadline: datetime
    must_have_requirements: dict[str, JsonValue]
    tech_requirements: dict[str, JsonValue]

class EventResponse(Schema):
    id: int
    tournament: int
    type: CalendarEventType
    title: str
    description: str
    link: str
    start_datetime: datetime
    icon: int | None = None
    created_at: datetime
    updated_at: datetime

class EventCreateRequest(Schema):
    tournament: int
    type: CalendarEventType
    title: str
    description: str = ''
    link: str = ''
    start_datetime: datetime
    icon: int | None = None

class EventUpdateRequest(Schema):
    tournament: int | None = None
    type: CalendarEventType | None = None
    title: str | None = None
    description: str | None = None
    link: str | None = None
    start_datetime: datetime | None = None
    icon: int | None = None

class DisqualificationRequest(Schema):
    action: str
    disqualification_reason: str = ''

class DisqualificationResponse(Schema):
    id: int
    team_id: int
    team_name: str
    tournament_id: int
    is_active: bool
    action: str

class CalendarEventResponse(Schema):
    id: int
    tournament: int
    type: CalendarEventType
    title: str
    description: str
    link: str
    start_datetime: datetime
    icon: int | None = None
    created_at: datetime
    updated_at: datetime

class CalendarRoundResponse(Schema):
    id: int
    tournament: int
    name: str
    description: dict[str, JsonValue]
    tech_requirements: dict[str, JsonValue]
    must_have_requirements: dict[str, JsonValue]
    criteria: list[CriterionResponse]
    start_date: datetime
    end_date: datetime
    passing_count: int | None = None
    evaluation_criteria: str
    materials: list[JsonValue]
    status: RoundStatus

class MyCalendarResponse(Schema):
    events: list[CalendarEventResponse]
    rounds: list[CalendarRoundResponse]

class ExportToGoogleCalendarRequest(Schema):
    event_ids: list[int] = []
    round_ids: list[int] = []

class ExportedCalendarItemResponse(Schema):
    type: str
    id: int
    google_event_id: str | None = None
    google_event_ids: list[str] | None = None
    html_link: str | None = None

class CalendarExportErrorResponse(Schema):
    type: str
    id: int
    error: str

class ExportToGoogleCalendarResponse(Schema):
    created: list[ExportedCalendarItemResponse]
    errors: list[CalendarExportErrorResponse]
