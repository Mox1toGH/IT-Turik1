"""Factory for seeded team submissions."""

from tournaments.models import Submission


def make_submission(
    *,
    team,
    round_obj,
    github_url: str,
    demo_video_url: str = '',
    live_demo_url: str = '',
    description: str = '',
):
    """Create or update a submission through the model's validation rules."""
    submission = Submission.objects.filter(team=team, round=round_obj).first()
    if submission is None:
        submission = Submission(team=team, round=round_obj)
    submission.github_url = github_url
    submission.demo_video_url = demo_video_url
    submission.live_demo_url = live_demo_url
    submission.description = description
    submission.created_by = team.captain
    submission.full_clean(exclude=['demo_video_file'])
    submission.save()
    return submission
