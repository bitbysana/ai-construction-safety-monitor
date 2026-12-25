import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="DetectionLog",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("time", models.DateTimeField(auto_now_add=True)),
                ("helmet", models.CharField(max_length=20)),
                ("vest", models.CharField(max_length=20)),
                ("glove", models.CharField(max_length=20)),
            ],
        ),
        migrations.CreateModel(
            name="Worker",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("name", models.CharField(max_length=100)),
                ("worker_id", models.CharField(max_length=50, unique=True)),
                ("location", models.CharField(max_length=100)),
                ("image", models.ImageField(upload_to="workers/")),
            ],
        ),
        migrations.CreateModel(
            name="Fine",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("time", models.DateTimeField(auto_now_add=True)),
                (
                    "violation_type",
                    models.CharField(
                        choices=[
                            ("NO_HELMET", "No Helmet"),
                            ("NO_VEST", "No Vest"),
                            ("NO_GLOVE", "No Glove"),
                            ("MULTIPLE", "Multiple Violations"),
                        ],
                        max_length=20,
                    ),
                ),
                ("amount", models.DecimalField(decimal_places=2, default=50.0, max_digits=10)),
                ("is_paid", models.BooleanField(default=False)),
                ("description", models.TextField(blank=True, null=True)),
                (
                    "detection_log",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        to="yolo.detectionlog",
                    ),
                ),
                (
                    "worker",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE, to="yolo.worker"
                    ),
                ),
            ],
            options={
                "ordering": ["-time"],
            },
        ),
        migrations.AddField(
            model_name="detectionlog",
            name="worker",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="yolo.worker"),
        ),
    ]
