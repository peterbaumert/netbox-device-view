from django.db import migrations, models


class Migration(migrations.Migration):
    # Stored device views keep their render mode.

    dependencies = [
        ("netbox_device_view", "0004_deviceview_render_mode"),
    ]

    operations = [
        migrations.AlterField(
            model_name="deviceview",
            name="grid_template_area",
            field=models.TextField(
                blank=True,
                default="",
                help_text=(
                    "Legacy CSS layout (deprecated). Leave this field empty when you use a "
                    "YAML layout."
                ),
            ),
        ),
        migrations.AlterField(
            model_name="deviceview",
            name="render_mode",
            field=models.CharField(
                max_length=10,
                choices=[("css", "CSS Grid (deprecated)"), ("svg", "SVG (default)")],
                default="svg",
                help_text=(
                    "Rendering engine to use for this device view. "
                    "'SVG' draws the YAML layout; a device view without a YAML layout shows its CSS layout. "
                    "'CSS Grid' is deprecated and will be removed in a future major version."
                ),
            ),
        ),
    ]
