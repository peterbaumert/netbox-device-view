# Changelog

## [0.8.0](https://github.com/peterbaumert/netbox-device-view/compare/v0.7.0...v0.8.0) (2026-12-31)


### Features

* make SVG the default render mode and deprecate CSS mode ([#87](https://github.com/peterbaumert/netbox-device-view/issues/87)) ([3bc8a2e](https://github.com/peterbaumert/netbox-device-view/commit/3bc8a2e3863af80b828be1a0be4f5ab6ef109366))
* show module variants in layouts with a front and a rear view ([#86](https://github.com/peterbaumert/netbox-device-view/issues/86)) ([3faa8cc](https://github.com/peterbaumert/netbox-device-view/commit/3faa8cce661597ebe3457a30d5fc02d06250aa24))


### Documentation

* refresh the README with SVG screenshots ([#90](https://github.com/peterbaumert/netbox-device-view/issues/90)) ([8978b28](https://github.com/peterbaumert/netbox-device-view/commit/8978b28a5cce8779bfd85dab210763cb90acf480))

### Upgrade notes

* **SVG is the default:** new device views use SVG mode. Existing device views keep their render mode. A REST API request that creates a device view without `render_mode` now gets `svg` instead of `css`; send `"render_mode": "css"` to keep the old behaviour.
* **CSS is deprecated:** CSS mode and CSS layouts still work, but a future major version will remove them. See [Move to SVG](https://peterbaumert.github.io/netbox-device-view/svg-renderer/#move-to-svg). SVG mode draws only the ports that are in the layout.
* **Virtual chassis:** if a member has no YAML layout, all members are now shown in CSS mode. Before, SVG mode showed an empty panel for that member.

## [0.7.0](https://github.com/peterbaumert/netbox-device-view/compare/v0.6.0...v0.7.0) (2026-12-26)


### Features

* add opt-in SVG hardware artwork for device layouts ([#82](https://github.com/peterbaumert/netbox-device-view/issues/82)) ([c75dd14](https://github.com/peterbaumert/netbox-device-view/commit/c75dd146f1e5699cb9430de4b2c07d584a311376))


### Bug Fixes

* preserve predictable Linux interface names as layout keys ([#81](https://github.com/peterbaumert/netbox-device-view/issues/81)) ([63ff325](https://github.com/peterbaumert/netbox-device-view/commit/63ff325e339b0171526a30e6a89b457012b04978))
* resolve name placeholders in the layout key preview ([#85](https://github.com/peterbaumert/netbox-device-view/issues/85)) ([dd9b199](https://github.com/peterbaumert/netbox-device-view/commit/dd9b199545487f9c5158eb3fc88512a9a29c533d))


### Documentation

* correct port keys in the Cisco examples ([#84](https://github.com/peterbaumert/netbox-device-view/issues/84)) ([e192445](https://github.com/peterbaumert/netbox-device-view/commit/e192445e64ee59656bc201da6a2c39f575803fa7))

### Upgrade notes

* **Linux interface names:** the layout key of a predictable Linux interface name (`en*`, `wl*`, `ww*`, `ib*`) is now the full name in lower case, so `enp3s0` and `enp4s0` no longer share one key. If a layout uses an old shortened key, that port stays empty until you change the key in the YAML or CSS layout, for example `eno-1` to `eno1`, `ens-4` to `ens4` and `enp-0` to `enp3s0`. Other names, such as `eth0` or `GigabitEthernet1/0/1`, keep their keys.
* **Cisco examples:** if you copied the `C9500-40X`, `C9500-24Y4C` or `C8300-2N2S-4T2X` example and its uplink or console ports are empty, copy it again or correct the keys. Existing layouts are not changed.

## [0.6.0](https://github.com/peterbaumert/netbox-device-view/compare/v0.5.0...v0.6.0) (2026-12-23)


### Features

* resolve device view components in one module ([#80](https://github.com/peterbaumert/netbox-device-view/issues/80)) ([8d45484](https://github.com/peterbaumert/netbox-device-view/commit/8d454843be9b25de30502b57705995dc789f3310))


### Documentation

* remove link to the private netbox-companion repository ([#78](https://github.com/peterbaumert/netbox-device-view/issues/78)) ([48fb41a](https://github.com/peterbaumert/netbox-device-view/commit/48fb41ae1914a7df902fd55636c6f1a8a48956aa))
* thank marcinpsk in the 0.5.0 changelog ([8dfe286](https://github.com/peterbaumert/netbox-device-view/commit/8dfe286e8b3b39e61bdbf7436edf1df49b6247ba))

### Upgrade notes

* **Shared port keys:** when two or more components on one face have the same layout key (for example an interface `Console` and a console port `Console`), the element is now a grey, dashed cell that links to none of them. Its popover lists each component.
* **Rendered-layout API:** such an element no longer has a hotspot. It is in the new `ambiguous` list of the panel, with its candidates. `schema_version` stays `1`, so clients must ignore fields that they do not know. A front port now binds only on the front face, and a rear port only on the rear face.
* **CSS mode colours:** CSS mode now uses the same port states as SVG mode. An interface with a cable but no far end is yellow, an unconnected console, console-server, front or rear port is grey instead of red, and a connected interface that is disabled is green with an X icon.
* **Cable Colors:** a port without a cable keeps its status colour. Only a cable without a colour shows the stripes.
* **Permissions:** the ports of a module that the user cannot view are hidden. Read-only roles need the **view** permission on **Module** (`dcim.module`) to see them.
* Run `collectstatic` after the upgrade, because the style sheets changed.

## [0.5.0](https://github.com/peterbaumert/netbox-device-view/compare/v0.4.0...v0.5.0) (2026-11-17)


### Features

* declare min_version and expand PyPI classifiers ([e9dbc63](https://github.com/peterbaumert/netbox-device-view/commit/e9dbc6373699a43c939b5949c459264105eebe52))
* highlight the currently-viewed device in a Virtual Chassis view ([b7061b3](https://github.com/peterbaumert/netbox-device-view/commit/b7061b334ec2167daa956ac1fbc8de49507ef447))
* implement Quick Search for Device Views list view ([2419c4d](https://github.com/peterbaumert/netbox-device-view/commit/2419c4def560bc04e297d62017f126ec0cd94327))
* import YAML and CSS layouts from Data Sources ([#68](https://github.com/peterbaumert/netbox-device-view/issues/68)) ([d911efb](https://github.com/peterbaumert/netbox-device-view/commit/d911efb1ee3bd2e2b2d16f2723373e07f59bb9c9))
* render console-server ports in device views ([#72](https://github.com/peterbaumert/netbox-device-view/issues/72)) ([6e604f8](https://github.com/peterbaumert/netbox-device-view/commit/6e604f8f534b1000b48b8d67136675feaf47370c))


### Bug Fixes

* apply the device view filter set to the list page and the API ([#74](https://github.com/peterbaumert/netbox-device-view/issues/74)) ([2a48382](https://github.com/peterbaumert/netbox-device-view/commit/2a48382ac4a9ad13ea33463c1b7ae3c99864c31e))
* build the catalog redirect from the route name ([#71](https://github.com/peterbaumert/netbox-device-view/issues/71)) ([bb788a9](https://github.com/peterbaumert/netbox-device-view/commit/bb788a96b863b5ba40372b0d262709cd96ae53e2))
* **ci:** repair COMPATIBILITY.md auto-insert; backfill missing rows ([42481ec](https://github.com/peterbaumert/netbox-device-view/commit/42481ec3d558609329e473bcd678c4861b5590aa))
* sanitize non-standard whitespace in Grid Template Area field ([3af7cad](https://github.com/peterbaumert/netbox-device-view/commit/3af7cad0b3cbda4dec4c112b1bf4a4e80de26800))
* show only objects that the user can view in device views ([#73](https://github.com/peterbaumert/netbox-device-view/issues/73)) ([b2869f2](https://github.com/peterbaumert/netbox-device-view/commit/b2869f229e188b2e5aa63c02be491d1dc4fb0310))
* validate yaml_layout on save and reject bad layout values ([#70](https://github.com/peterbaumert/netbox-device-view/issues/70)) ([01910e2](https://github.com/peterbaumert/netbox-device-view/commit/01910e2b5463bdb000460492f88258b5873dd35d))

### Upgrade notes

* **Permissions:** the device page panel, the Device View tab and the rendered-layout API now show only objects the user can view: the device view, virtual chassis members, ports, modules, peers and cables. Users need the **view** permission on **Device View** (`netbox_device_view.deviceview`) to see the panel or the tab; add it to read-only roles before upgrading. The Device View tab now also applies object-level permission constraints on the device.
* **API filters:** `GET /api/plugins/device_view/device-view/` now applies its filters (before, it ignored them and returned every device view). `device_type` and `manufacturer` take slugs; use `device_type_id` and `manufacturer_id` for IDs. The list page no longer shows the Bulk Edit, Bulk Rename and Bulk Delete buttons, which never worked.
* New dependency `tinycss2>=1.5`. pip installs it with the plugin; NetBox does not ship it, so a custom image or an offline install needs it too.
* Saving a device view now parses its YAML layout, so the edit form, bulk import and REST API reject a layout that does not parse. A stored layout that does not parse shows a warning on the device page instead of a server error.
* Layout rendering changes for stored layouts: a variant that names a view the layout does not define now creates that view with its own face (rear instead of front), and merged views (`copy_from`, variants) keep every element that shares a key instead of only the last one.
* Console-server ports are now collected. In CSS mode, a layout without areas for their keys shows them as extra cells; add the keys to the layout. SVG mode does not draw them.

### Thanks

A big thank you to [@marcinpsk](https://github.com/marcinpsk), who contributed for the first time in this release: the Data Source import (#68), branching tests in CI (#69), layout validation (#70), the catalog redirect fix (#71), console-server ports (#72), object permissions (#73) and the device view filters (#74).

## [0.4.0](https://github.com/peterbaumert/netbox-device-view/compare/v0.3.0...v0.4.0) (2026-08-20)


### Features

* add versioned rendered-layout API endpoint for API clients ([#66](https://github.com/peterbaumert/netbox-device-view/issues/66)) ([e007562](https://github.com/peterbaumert/netbox-device-view/commit/e007562b78f2049089136b52fbbb9430f8b92b6f))


### Bug Fixes

* **ci:** pin ruff-action to v4.1.0 (no floating v4 tag exists yet) ([2c849a0](https://github.com/peterbaumert/netbox-device-view/commit/2c849a0c7e872f10ab1025c128e9e42df063618d))
* **lint:** resolve all ruff violations; exclude migrations from linting ([4c69e97](https://github.com/peterbaumert/netbox-device-view/commit/4c69e9720a9065393b7d47fafba7a38f99b40af3))

## [0.3.0](https://github.com/peterbaumert/netbox-device-view/compare/v0.3.0...v0.3.0) (2026-05-03)


### Features

* add SVG renderer with render_mode field and 58 new tests ([19f0308](https://github.com/peterbaumert/netbox-device-view/commit/19f03080152fc3e37ec6cfe011b00f7610f894a5))
* add YAML layout examples for 10 device types ([19f0308](https://github.com/peterbaumert/netbox-device-view/commit/19f03080152fc3e37ec6cfe011b00f7610f894a5))
* add YAML layout system with CSS Grid renderer ([19f0308](https://github.com/peterbaumert/netbox-device-view/commit/19f03080152fc3e37ec6cfe011b00f7610f894a5))
* click navigates to port detail; tooltip adds Trace link ([5c1a5d8](https://github.com/peterbaumert/netbox-device-view/commit/5c1a5d8df9f6749c800960e6acb8914101291220))
* improve device view list table — linked device type, count, layout badges, render mode ([19f0308](https://github.com/peterbaumert/netbox-device-view/commit/19f03080152fc3e37ec6cfe011b00f7610f894a5))
* order virtual chassis panels by physical rack position respecting desc_units ([e36d323](https://github.com/peterbaumert/netbox-device-view/commit/e36d3230df3db8066b39f38c412bdad557f3e0a0))
* **svg:** add partial connection indicator for SVG renderer ([#62](https://github.com/peterbaumert/netbox-device-view/issues/62)) ([5927254](https://github.com/peterbaumert/netbox-device-view/commit/59272545d9638e3a310478c8b7364c88000ba6ee)), closes [#61](https://github.com/peterbaumert/netbox-device-view/issues/61)
* switch tooltip to popover so Trace link is clickable ([be54797](https://github.com/peterbaumert/netbox-device-view/commit/be547977abf641c85b3cd0fe47da1280e48d95c0))


### Bug Fixes

* 17 numeric ports only ([19f0308](https://github.com/peterbaumert/netbox-device-view/commit/19f03080152fc3e37ec6cfe011b00f7610f894a5))
* apply detail/trace link changes to ports.html ([a7fa915](https://github.com/peterbaumert/netbox-device-view/commit/a7fa915768ed610435bfeaf6b4987baeec31938d))
* detect horizontal col_span in css_to_yaml; add C9500-24Y4C YAML layout ([e361c46](https://github.com/peterbaumert/netbox-device-view/commit/e361c463fc4e00f64227919b6ec4df8997802079))
* equal 500ms show/hide delay on popovers to prevent overlap ([92cbaf5](https://github.com/peterbaumert/netbox-device-view/commit/92cbaf5e42210b05fa6ac88c4ec1f1f9d963280f))
* keep popover open when cursor moves into it ([b837b5c](https://github.com/peterbaumert/netbox-device-view/commit/b837b5c2ab150fee6099a6a1aba09f74acac6465))
* remove unused pytest import in test_css_to_yaml ([dff5c4f](https://github.com/peterbaumert/netbox-device-view/commit/dff5c4f311ce7247118fc1a7167b422ecfc3a637))
* scope partial-connection indicator to correct chassis panel in virtual chassis ([4522dbe](https://github.com/peterbaumert/netbox-device-view/commit/4522dbebf77b99895b80993309829f1b2d8ad965))
* show virtual chassis name in device view card header ([013c741](https://github.com/peterbaumert/netbox-device-view/commit/013c741df7a08fb79c4bb126cd4fd83de7b34926))
* suppress partial-connection indicator on patch panel ports ([a0a81c2](https://github.com/peterbaumert/netbox-device-view/commit/a0a81c235f7856d4caa7d5f49f2e97940b0aacf8))
* SVG JS — escapejs, nocolor pattern and pointer-events; patch panel SVG rendering on device tab ([19f0308](https://github.com/peterbaumert/netbox-device-view/commit/19f03080152fc3e37ec6cfe011b00f7610f894a5))
* use window.Popover (NetBox global) and manually init CSS grid popovers ([f111350](https://github.com/peterbaumert/netbox-device-view/commit/f1113509bb8ba8817e112d7dd6cf53b13a14f2d1))
* YAML examples — correct stylenames, interface prefixes, C2960X layout ([19f0308](https://github.com/peterbaumert/netbox-device-view/commit/19f03080152fc3e37ec6cfe011b00f7610f894a5))


### Documentation

* add C9200-48PXG layout examples with C9200-NM-4X variant ([8a8963b](https://github.com/peterbaumert/netbox-device-view/commit/8a8963b0da9e4fa22e2ee72549fb161949a61ea6))
* add YAML layout schema reference and update README ([19f0308](https://github.com/peterbaumert/netbox-device-view/commit/19f03080152fc3e37ec6cfe011b00f7610f894a5))
* correct C9200-48PXG port types for ports 41-48 ([db119eb](https://github.com/peterbaumert/netbox-device-view/commit/db119eb49b182f844f983cc1af8a89e334810fa8))
* redesign port-status SVG example — vertical card layout ([27864bd](https://github.com/peterbaumert/netbox-device-view/commit/27864bd0d59bc7e6e734e50fc00eb0e2d654a814))
* set up MkDocs Material site with port status SVG example ([#63](https://github.com/peterbaumert/netbox-device-view/issues/63)) ([154b7e6](https://github.com/peterbaumert/netbox-device-view/commit/154b7e6bf4bccb8ef82ad47adbc5eaf746626da4))


### Miscellaneous Chores

* release 0.3.0 ([19f0308](https://github.com/peterbaumert/netbox-device-view/commit/19f03080152fc3e37ec6cfe011b00f7610f894a5))
* trigger release-please for 0.3.0 ([0393c19](https://github.com/peterbaumert/netbox-device-view/commit/0393c19b33975c35f476e4ca8da416f1575d0af3))

## [0.2.0](https://github.com/peterbaumert/netbox-device-view/compare/v0.1.15...v0.2.0) (2026-04-03)


### Features

* add device_tab_position config ([cc7405a](https://github.com/peterbaumert/netbox-device-view/commit/cc7405ac3ebd89dcf9b0253165c59db2756a7dd7))
* show live stylename preview on add/edit form ([cf9d615](https://github.com/peterbaumert/netbox-device-view/commit/cf9d6159da82a3bd845c949b23300bf9f194432d))


### Documentation

* rewrite README and add COMPATIBILITY.md ([0171d33](https://github.com/peterbaumert/netbox-device-view/commit/0171d33ed23abf83a1345e4cc456b0c35a1ff78d))
