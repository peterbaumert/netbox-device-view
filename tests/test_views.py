"""Request-level tests for the plugin's helper views."""

from dcim.models import (
    Cable,
    Device,
    DeviceRole,
    DeviceType,
    Interface,
    Manufacturer,
    Module,
    ModuleBay,
    ModuleType,
    RearPort,
    Site,
    VirtualChassis,
)
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from users.models import User

from netbox_device_view.models import DeviceView, RenderMode

from .browser import browser_page

INTERFACES_URL = "plugins:netbox_device_view:devicetype_interfaces"
GRID = '.deviceview.area{grid-template-areas:"gi1 port-1";}'


class DeviceTypeInterfacesViewTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_user(username="viewer"))

    def test_non_ascii_or_oversized_device_type_id_returns_empty_list(self):
        for value in ("²", "١", "9" * 5000):
            with self.subTest(value=value[:8]):
                response = self.client.get(
                    reverse(INTERFACES_URL), {"device_type_id": value}
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), [])

    def test_device_type_id_above_bigint_is_not_queried(self):
        # PostgreSQL compares a bigint id with a larger value as numeric, without the index.
        value = str(2**63)
        with CaptureQueriesContext(connection) as queries:
            response = self.client.get(
                reverse(INTERFACES_URL), {"device_type_id": value}
            )
        self.assertEqual(response.json(), [])
        self.assertFalse([q["sql"] for q in queries if value in q["sql"]])


LAYOUT = "version: 1\nviews:\n  front:\n    elements: [{key: gi1}, {key: port-1}]\n"


FACES_LAYOUT = """
version: 1
canvas: {columns: 3, rows: 1}
views:
  front:
    elements: [{kind: interface, key: gi-1, at: {row: 1, col: 1}}]
  rear:
    elements: [{kind: interface, key: mgmt-0, at: {row: 1, col: 1}}]
variants:
  NM-FRONT:
    view: front
    elements: [{kind: interface, key: te-1, at: {row: 1, col: 2}}]
  NM-REAR:
    view: rear
    elements: [{kind: interface, key: te-2, at: {row: 1, col: 2}}]
"""


class DeviceViewTabTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        manufacturer = Manufacturer.objects.create(name="Mfr", slug="mfr")
        cls.device_type = DeviceType.objects.create(
            manufacturer=manufacturer, model="Switch", slug="switch"
        )
        cls.device = Device.objects.create(
            name="sw1",
            device_type=cls.device_type,
            site=Site.objects.create(name="Site", slug="site"),
            role=DeviceRole.objects.create(name="Role", slug="role"),
        )
        cls.device_view = DeviceView.objects.create(
            device_type=cls.device_type, grid_template_area=GRID, yaml_layout=LAYOUT
        )
        cls.user = User.objects.create_user(username="admin", is_superuser=True)

    def setUp(self):
        self.client.force_login(self.user)

    def _tab(self, render_mode):
        DeviceView.objects.filter(pk=self.device_view.pk).update(
            render_mode=render_mode
        )
        response = self.client.get(
            reverse("dcim:device_deviceview", kwargs={"pk": self.device.pk})
        )
        self.assertEqual(response.status_code, 200)
        return response

    def test_css_mode_renders_one_grid_per_device(self):
        Interface.objects.create(device=self.device, name="Gi1", type="1000base-t")
        response = self._tab(RenderMode.CSS)
        self.assertContains(response, 'class="deviceview area dsw1', count=1)
        self.assertNotContains(response, 'class="dv-svg-wrapper')

    def test_css_mode_keeps_the_interfaces_of_a_device_named_rear(self):
        Device.objects.filter(pk=self.device.pk).update(name="Rear")
        Interface.objects.create(device=self.device, name="Gi1", type="1000base-t")
        RearPort.objects.create(
            device=self.device, name="Port 1", type="8p8c", positions=1
        )
        response = self._tab(RenderMode.CSS)
        self.assertContains(response, 'data-bs-title="Gi1"', count=1)
        self.assertContains(response, 'data-bs-title="Port 1"', count=1)

    def test_svg_mode_renders_a_panel_for_each_virtual_chassis_member(self):
        chassis = VirtualChassis.objects.create(name="vc")
        Device.objects.filter(pk=self.device.pk).update(
            virtual_chassis=chassis, vc_position=1
        )
        other = Device.objects.create(
            name="sw2",
            device_type=self.device_type,
            site=self.device.site,
            role=self.device.role,
            virtual_chassis=chassis,
            vc_position=2,
        )
        for device in (self.device, other):
            Interface.objects.create(device=device, name="Gi1", type="1000base-t")
        response = self._tab(RenderMode.SVG)
        self.assertContains(response, 'id="dv-svg-wrapper-1"', count=1)
        self.assertContains(response, 'id="dv-svg-wrapper-2"', count=1)

    def test_a_member_without_a_device_view_hides_the_virtual_chassis_view(self):
        chassis = VirtualChassis.objects.create(name="vc")
        Device.objects.filter(pk=self.device.pk).update(
            virtual_chassis=chassis, vc_position=1
        )
        Device.objects.create(
            name="sw2",
            device_type=DeviceType.objects.create(
                manufacturer=self.device_type.manufacturer, model="Other", slug="other"
            ),
            site=self.device.site,
            role=self.device.role,
            virtual_chassis=chassis,
            vc_position=2,
        )
        Interface.objects.create(device=self.device, name="Gi1", type="1000base-t")
        for render_mode in (RenderMode.SVG, RenderMode.CSS):
            with self.subTest(render_mode):
                response = self._tab(render_mode)
                self.assertNotContains(response, 'class="dv-svg-wrapper')
                self.assertNotContains(response, 'class="deviceview area')

    def test_svg_mode_shows_the_css_layout_without_a_yaml_layout(self):
        DeviceView.objects.filter(pk=self.device_view.pk).update(yaml_layout="")
        Interface.objects.create(device=self.device, name="Gi1", type="1000base-t")
        response = self._tab(RenderMode.SVG)
        self.assertContains(response, 'class="deviceview area dsw1', count=1)

    def test_svg_mode_shows_css_when_a_chassis_member_has_no_yaml_layout(self):
        chassis = VirtualChassis.objects.create(name="vc")
        Device.objects.filter(pk=self.device.pk).update(
            virtual_chassis=chassis, vc_position=1
        )
        other_type = DeviceType.objects.create(
            manufacturer=self.device_type.manufacturer, model="Other", slug="other"
        )
        DeviceView.objects.create(device_type=other_type, grid_template_area=GRID)
        other = Device.objects.create(
            name="sw2",
            device_type=other_type,
            site=self.device.site,
            role=self.device.role,
            virtual_chassis=chassis,
            vc_position=2,
        )
        for device in (self.device, other):
            Interface.objects.create(device=device, name="Gi1", type="1000base-t")
        response = self._tab(RenderMode.SVG)
        self.assertNotContains(response, 'class="dv-svg-wrapper')
        for position in (1, 2):
            self.assertContains(
                response, f'class="deviceview area d{position}', count=1
            )

    def test_svg_mode_renders_the_panel_of_the_device(self):
        Interface.objects.create(device=self.device, name="Gi1", type="1000base-t")
        response = self._tab(RenderMode.SVG)
        self.assertContains(response, 'id="dv-svg-wrapper-sw1"', count=1)

    def test_svg_mode_renders_all_panels_when_no_port_key_is_the_device_name(self):
        # Patch panel ports have the keys "Front" and "Rear".
        RearPort.objects.create(
            device=self.device, name="Port 1", type="8p8c", positions=1
        )
        response = self._tab(RenderMode.SVG)
        self.assertContains(response, 'id="dv-svg-wrapper-sw1"', count=1)

    def test_svg_mode_shows_the_modules_of_the_front_and_the_rear(self):
        DeviceView.objects.filter(pk=self.device_view.pk).update(
            yaml_layout=FACES_LAYOUT
        )
        for name in ("Gi1", "mgmt0"):
            Interface.objects.create(device=self.device, name=name, type="1000base-t")
        for model, interface in (("NM-FRONT", "te1"), ("NM-REAR", "te2")):
            module = Module.objects.create(
                device=self.device,
                module_bay=ModuleBay.objects.create(device=self.device, name=model),
                module_type=ModuleType.objects.create(
                    manufacturer=self.device_type.manufacturer, model=model
                ),
            )
            Interface.objects.create(
                device=self.device, module=module, name=interface, type="10gbase-x-sfpp"
            )
        with browser_page(self._tab(RenderMode.SVG).content.decode()) as page:
            for face, keys in (
                ("front", ["gi-1", "te-1"]),
                ("rear", ["mgmt-0", "te-2"]),
            ):
                ports = page.locator(f"svg.dv-face-{face} [data-stylename]")
                self.assertEqual(
                    ports.evaluate_all("els => els.map(e => e.dataset.stylename)"), keys
                )
                for port in ports.all():
                    self.assertTrue(port.is_visible())
                    self.assertTrue(port.get_attribute("data-href"))

        response = self.client.get(
            reverse(
                "plugins-api:netbox_device_view-api:device_rendered_layout",
                kwargs={"pk": self.device.pk},
            )
        )
        self.assertEqual(
            {
                panel["key"]: [spot["name"] for spot in panel["hotspots"]]
                for panel in response.json()["panels"]
            },
            {"front": ["Gi1", "te1"], "rear": ["mgmt0", "te2"]},
        )

    def test_svg_mode_without_ports_renders_no_panel(self):
        response = self._tab(RenderMode.SVG)
        self.assertNotContains(response, 'class="dv-svg-wrapper')

    def test_the_tab_reads_the_cables_with_the_components(self):
        peer = Device.objects.create(
            name="peer",
            device_type=self.device_type,
            site=self.device.site,
            role=self.device.role,
        )
        counts = []
        for count in (2, 6):
            Interface.objects.filter(device__in=(self.device, peer)).delete()
            for n in range(count):
                Cable(
                    a_terminations=[
                        Interface.objects.create(
                            device=self.device, name=f"Gi{n}", type="1000base-t"
                        )
                    ],
                    b_terminations=[
                        Interface.objects.create(
                            device=peer, name=f"Gi{n}", type="1000base-t"
                        )
                    ],
                ).save()
            with CaptureQueriesContext(connection) as queries:
                self._tab(RenderMode.CSS)
            counts.append(
                len([q for q in queries if q["sql"].startswith('SELECT "dcim_cable"')])
            )
        self.assertEqual(counts[0], counts[1])
