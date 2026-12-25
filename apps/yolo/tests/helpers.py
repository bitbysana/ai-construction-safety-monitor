from ..models import Worker


def create_worker(name="Test Worker", worker_id="W-1"):
    return Worker.objects.create(
        name=name,
        worker_id=worker_id,
        location="Block A",
        image="workers/missing.jpg",
    )
