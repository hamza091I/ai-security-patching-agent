"""Every /api/v1/ endpoint in one list. Grouped the same way as the files in scanner/api/."""
from django.urls import path

from scanner.api import (account_views as account, auth_views as auth, finding_views as findings,
                         insight_views as insights, integration_sync_views as sync, integration_views as integrations,
                         job_views as jobs, key_views as keys, misc_views as misc, project_views as projects,
                         review_views as review, scan_views as scans, team_views as team, two_factor_views as twofa,
                         workspace_views as workspaces)

urlpatterns = [
    # Accounts
    path("auth/session/", auth.SessionView.as_view(), name="auth_session"),
    path("auth/login/", auth.LoginView.as_view(), name="auth_login"),
    path("auth/login/2fa/", twofa.TwoFactorLoginView.as_view(), name="auth_login_2fa"),
    path("auth/signup/", auth.SignupView.as_view(), name="auth_signup"),
    path("auth/logout/", auth.LogoutView.as_view(), name="auth_logout"),
    path("auth/password-reset/", account.PasswordResetRequestView.as_view(), name="password_reset_request"),
    path("auth/password-reset/confirm/", account.PasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("auth/verify-email/", account.VerifyEmailView.as_view(), name="verify_email"),
    path("auth/verify-email/resend/", account.ResendVerificationView.as_view(), name="verify_email_resend"),
    path("auth/change-password/", account.ChangePasswordView.as_view(), name="change_password"),
    path("auth/2fa/setup/", twofa.TwoFactorSetupView.as_view(), name="two_factor_setup"),
    path("auth/2fa/disable/", twofa.TwoFactorDisableView.as_view(), name="two_factor_disable"),
    path("me/data/", account.MyDataView.as_view(), name="my_data"),
    # Workspaces and people
    path("workspaces/", workspaces.WorkspacesView.as_view(), name="workspaces"),
    path("workspaces/switch/", workspaces.SwitchWorkspaceView.as_view(), name="workspace_switch"),
    path("team/", team.TeamView.as_view(), name="team"),
    path("team/<int:user_id>/", team.MemberView.as_view(), name="team_member"),
    path("team/invites/accept/", workspaces.AcceptInviteView.as_view(), name="invite_accept"),
    # Scanning
    path("scan/", scans.ScanView.as_view(), name="scan"),
    path("scans/", scans.HistoryView.as_view(), name="scans"),
    path("scans/<int:scan_id>/", scans.ScanDetailView.as_view(), name="scan_detail"),
    path("scan-jobs/", jobs.JobsView.as_view(), name="scan_jobs"),
    path("scan-jobs/<int:job_id>/", jobs.JobView.as_view(), name="scan_job"),
    path("findings/", findings.FindingsView.as_view(), name="findings"),
    path("findings/<int:finding_id>/", findings.FindingView.as_view(), name="finding"),
    path("findings/<int:finding_id>/explain/", review.ExplainFindingView.as_view(), name="finding_explain"),
    path("reviews/", review.ReviewQueueView.as_view(), name="reviews"),
    path("reviews/<int:request_id>/", review.ReviewDecisionView.as_view(), name="review_decision"),
    path("projects/", projects.ProjectsView.as_view(), name="projects"),
    path("projects/<int:project_id>/", projects.ProjectView.as_view(), name="project"),
    # Insights
    path("overview/", insights.OverviewView.as_view(), name="overview"),
    path("engines/", insights.EngineStatsView.as_view(), name="engines"),
    path("benchmark/", insights.BenchmarkView.as_view(), name="benchmark"),
    path("usage/", insights.UsageView.as_view(), name="usage"),
    path("audit-logs/", misc.AuditLogView.as_view(), name="audit_logs"),
    path("reports/export/", misc.ReportExportView.as_view(), name="report_export"),
    # Keys and integrations
    path("api-keys/", keys.KeysView.as_view(), name="api_keys"),
    path("api-keys/<str:prefix>/<str:action>/", keys.KeyActionView.as_view(), name="api_key_action"),
    path("integrations/", integrations.IntegrationsView.as_view(), name="integrations"),
    path("integrations/<int:integration_id>/oauth/start/", integrations.OAuthStartView.as_view(), name="integration_oauth_start"),
    path("integrations/<str:provider>/callback/", integrations.OAuthCallbackView.as_view(), name="integration_oauth_callback"),
    path("integrations/<int:integration_id>/repositories/", sync.RepositoriesView.as_view(), name="integration_repositories"),
    path("integrations/<int:integration_id>/branches/", sync.BranchesView.as_view(), name="integration_branches"),
    path("integrations/<int:integration_id>/sync/", sync.SyncView.as_view(), name="integration_sync"),
    path("integrations/<int:integration_id>/events/", sync.EventsView.as_view(), name="integration_events"),
    path("integrations/<int:integration_id>/events/<int:event_id>/publish/", sync.PublishEventView.as_view(), name="integration_publish"),
    path("webhooks/<str:provider>/<int:integration_id>/", sync.WebhookView.as_view(), name="repository_webhook"),
    # Public
    path("contact/", misc.ContactView.as_view(), name="contact"),
    path("rum/", misc.RumView.as_view(), name="rum"),
]
