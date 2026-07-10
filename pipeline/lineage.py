from datetime import datetime, timezone
from openlineage.client import OpenLineageClient
from openlineage.client.run import RunEvent, RunState, Run, Job, Dataset
from pipeline.config import NAMESPACE

# Inicialização tardia (lazy init) para facilitar testes
_client = None

def get_client():
    global _client
    if _client is None:
        _client = OpenLineageClient()
    return _client

def emit_event(event_type, run_id, job_name, inputs=None, outputs=None):
    """
    Constrói e envia um RunEvent de linhagem para o servidor do Marquez.
    """
    event = RunEvent(
        eventType=event_type,
        eventTime=datetime.now(timezone.utc).isoformat(),
        run=Run(runId=run_id),
        job=Job(namespace=NAMESPACE, name=job_name),
        inputs=inputs or [],
        outputs=outputs or []
    )
    try:
        get_client().emit(event)
        print(f"   [Lineage] Evento {event_type.value} enviado para o Job '{job_name}'")
    except Exception as e:
        print(f"   [Lineage-Warning] Não foi possível enviar os metadados: {e}")
