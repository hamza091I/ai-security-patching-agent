"""Turn on Sentry and OpenTelemetry tracing when their env vars are set.

Both are optional: install requirements-optional.txt, then set SENTRY_DSN
and/or OTEL_EXPORTER_OTLP_ENDPOINT. Nothing happens otherwise.
"""
import logging

logger = logging.getLogger("tarmeem")


def start_sentry(dsn):
    try:
        import sentry_sdk
    except ImportError:
        logger.warning("sentry_not_installed")
        return
    sentry_sdk.init(dsn=dsn, traces_sample_rate=0.1, send_default_pii=False)


def start_tracing(service_name="tarmeem-web"):
    try:
        from opentelemetry import trace
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        from opentelemetry.instrumentation.django import DjangoInstrumentor
        from opentelemetry.instrumentation.psycopg import PsycopgInstrumentor
        from opentelemetry.instrumentation.requests import RequestsInstrumentor
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
    except ImportError:
        logger.warning("opentelemetry_not_installed")
        return
    provider = TracerProvider(resource=Resource.create({"service.name": service_name}))
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(provider)
    DjangoInstrumentor().instrument()
    PsycopgInstrumentor().instrument()
    RequestsInstrumentor().instrument()


def start(service_name="tarmeem-web"):
    from django.conf import settings

    if settings.SENTRY_DSN:
        start_sentry(settings.SENTRY_DSN)
    if settings.OTEL_EXPORTER_OTLP_ENDPOINT:
        start_tracing(service_name)
