from django.core.exceptions import ValidationError
from django.db import models
from netbox.models import NetBoxModel

from .layout.parser import LayoutParseError, parse


class RenderMode(models.TextChoices):
    CSS = "css", "CSS Grid (deprecated)"
    SVG = "svg", "SVG (default)"


class DeviceView(NetBoxModel):
    device_type = models.OneToOneField(
        to="dcim.DeviceType",
        on_delete=models.PROTECT,
        related_name="+",
    )

    grid_template_area = models.TextField(
        blank=True,
        default="",
        help_text=(
            "Legacy CSS layout (deprecated). Leave this field empty when you use a "
            "YAML layout."
        ),
    )

    yaml_layout = models.TextField(
        blank=True,
        default="",
        help_text=(
            "YAML-based layout definition. When provided, this takes precedence over "
            "the legacy CSS grid_template_area field for rendering. "
            "See the documentation for the schema reference."
        ),
    )

    render_mode = models.CharField(
        max_length=10,
        choices=RenderMode.choices,
        default=RenderMode.SVG,
        help_text=(
            "Rendering engine to use for this device view. "
            "'SVG' draws the YAML layout; a device view without a YAML layout shows its CSS layout. "
            "'CSS Grid' is deprecated and will be removed in a future major version."
        ),
    )

    class Meta:
        ordering = ("device_type",)

    def __str__(self):
        return f"{self.device_type.manufacturer} {self.device_type.model}"

    def clean_fields(self, exclude=None):
        # A field-level check, so full_clean(exclude=["yaml_layout"]) skips the parse.
        errors = {}
        try:
            super().clean_fields(exclude=exclude)
        except ValidationError as exc:
            errors = exc.update_error_dict(errors)
        if "yaml_layout" not in (exclude or ()) and self.has_yaml_layout:
            try:
                parse(self.yaml_layout)
            except LayoutParseError as exc:
                errors.setdefault("yaml_layout", []).append(str(exc))
        if (
            "grid_template_area" not in (exclude or ())
            and not self.has_yaml_layout
            and not (self.grid_template_area or "").strip()
        ):
            errors.setdefault("grid_template_area", []).append(
                "Enter a YAML layout or a CSS layout."
            )
        if errors:
            raise ValidationError(errors)

    def get_render_mode_color(self):
        return {"css": "secondary", "svg": "info"}.get(self.render_mode, "secondary")

    @property
    def has_yaml_layout(self):
        """Return True if a YAML layout is defined for this device view."""
        return bool(self.yaml_layout and self.yaml_layout.strip())

    @property
    def use_svg(self):
        """Return True when SVG rendering is selected AND a YAML layout is available."""
        return self.render_mode == RenderMode.SVG and self.has_yaml_layout
