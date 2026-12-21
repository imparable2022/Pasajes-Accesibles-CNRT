import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "pasajes_accesibles_cnrt" / "app.py"
SOURCE = APP.read_text(encoding="utf-8")


class LoginUiContractTests(unittest.TestCase):
    def test_login_requires_credential_without_asking_for_sex(self):
        self.assertIn('name="Número de credencial"', SOURCE)
        self.assertIn('if not cred:', SOURCE)
        self.assertNotIn('self.sex', SOURCE)
        self.assertNotIn('"sex":', SOURCE)


class SearchUiContractTests(unittest.TestCase):
    def test_main_menu_uses_simple_search_name(self):
        self.assertIn('("&Buscar pasajes", self._show_search)', SOURCE)
        self.assertNotIn('Buscar pasajes en todas las fechas', SOURCE)

    def test_locality_fields_are_single_editable_comboboxes(self):
        self.assertIn('self.origin_combo = wx.ComboBox(', SOURCE)
        self.assertIn('self.destination_combo = wx.ComboBox(', SOURCE)
        self.assertIn('style=wx.CB_DROPDOWN | wx.TE_PROCESS_ENTER', SOURCE)
        self.assertIn('self.origin_combo.Bind(wx.EVT_TEXT', SOURCE)
        self.assertIn('self.destination_combo.Bind(wx.EVT_TEXT', SOURCE)
        self.assertIn('self.origin_combo.Bind(wx.EVT_TEXT_ENTER', SOURCE)
        self.assertIn('self.destination_combo.Bind(wx.EVT_TEXT_ENTER', SOURCE)
        self.assertIn('self.origin_combo.Bind(wx.EVT_COMBOBOX', SOURCE)
        self.assertIn('self.destination_combo.Bind(wx.EVT_COMBOBOX', SOURCE)
        self.assertIn('wx.WXK_UP', SOURCE)
        self.assertIn('wx.WXK_DOWN', SOURCE)
        self.assertNotIn('name="Resultados de origen"', SOURCE)
        self.assertNotIn('name="Resultados de destino"', SOURCE)
        self.assertNotIn('self.origin_list = wx.ListBox', SOURCE)
        self.assertNotIn('self.destination_list = wx.ListBox', SOURCE)

    def test_date_can_be_edited_or_selected_by_day_month_year(self):
        self.assertIn('self._build_date_editor(self.specific_sizer, "Fecha", "travel"', SOURCE)
        self.assertIn('self._build_date_editor(self.range_sizer, "Desde", "from"', SOURCE)
        self.assertIn('self._build_date_editor(self.range_sizer, "Hasta", "to"', SOURCE)
        self.assertIn('wx.WXK_UP', SOURCE)
        self.assertIn('wx.WXK_DOWN', SOURCE)
        self.assertIn('name=f"{label}, día"', SOURCE)
        self.assertIn('name=f"{label}, mes"', SOURCE)
        self.assertIn('name=f"{label}, año"', SOURCE)

    def test_search_mode_static_box_owns_its_radio_buttons(self):
        self.assertIn('self.mode_specific = wx.RadioButton(\n            mode_box.GetStaticBox(),', SOURCE)
        self.assertIn('self.mode_range = wx.RadioButton(\n            mode_box.GetStaticBox(),', SOURCE)
        self.assertIn('self.mode_all = wx.RadioButton(\n            mode_box.GetStaticBox(),', SOURCE)

    def test_search_mode_uses_radio_buttons_with_requested_shortcuts(self):
        self.assertIn('label="Buscar fecha e&specífica"', SOURCE)
        self.assertIn('label="Buscar ran&go de fechas"', SOURCE)
        self.assertIn('label="Escanear todas las fechas disponibl&es"', SOURCE)
        self.assertIn('name="Escanear todas las fechas disponibles"', SOURCE)
        self.assertIn('style=wx.RB_GROUP', SOURCE)
        self.assertIn('wx.EVT_RADIOBUTTON', SOURCE)
        self.assertNotIn('Limitar el escaneo a un rango de fechas', SOURCE)

    def test_search_screen_has_show_filter_with_alt_r_and_free_only_default(self):
        self.assertIn('self.show_services = wx.RadioBox(', SOURCE)
        self.assertIn('label="Most&rar"', SOURCE)
        self.assertIn('choices=["Mostrar solo servicios libres", "Mostrar todos los servicios"]', SOURCE)
        self.assertIn('self.show_services.SetSelection(0)', SOURCE)
        self.assertIn('include_unavailable=self.show_services.GetSelection() == 1', SOURCE)
        self.assertIn('"show_services_index": self.show_services.GetSelection()', SOURCE)

    def test_only_controls_for_selected_mode_are_shown(self):
        self.assertIn('self.specific_panel.Show(specific)', SOURCE)
        self.assertIn('self.range_panel.Show(ranged)', SOURCE)
        self.assertIn('scan_all = self.mode_all.GetValue()', SOURCE)
        self.assertIn('self.range_panel.Hide()', SOURCE)

    def test_search_button_changes_singular_plural_and_keeps_alt_f(self):
        self.assertIn('self.search_dates_button.SetLabel("Buscar &fecha")', SOURCE)
        self.assertIn('self.search_dates_button.SetLabel("Buscar &fechas")', SOURCE)
        self.assertIn('self.search_dates_button.SetLabel("Escanear todas las &fechas disponibles")', SOURCE)
        self.assertIn('self._start_scan(None, None)', SOURCE)
        self.assertIn('self.search_dates_button.Bind(wx.EVT_BUTTON, self.on_search_dates)', SOURCE)

    def test_scan_all_is_an_independent_third_option(self):
        self.assertIn('self.mode_all = wx.RadioButton(', SOURCE)
        self.assertIn('label="Escanear todas las fechas disponibl&es"', SOURCE)
        self.assertIn('self.mode_all.Bind(wx.EVT_RADIOBUTTON, self._on_search_mode_change)', SOURCE)
        self.assertIn('self.mode_all.SetValue(True)', SOURCE)
        self.assertIn('self._start_scan(None, None)', SOURCE)
        self.assertIn('self.specific_panel.Show(specific)', SOURCE)
        self.assertIn('self.range_panel.Show(ranged)', SOURCE)

    def test_changing_search_mode_keeps_focus_on_selected_radio_button(self):
        self.assertIn('selected_mode = (', SOURCE)
        self.assertIn('self.mode_specific if specific else', SOURCE)
        self.assertIn('self.mode_range if ranged else', SOURCE)
        self.assertIn('self.mode_all', SOURCE)
        self.assertIn('wx.CallAfter(selected_mode.SetFocus)', SOURCE)
        self.assertNotIn('self.travel_date.SetFocus()\n            elif ranged:', SOURCE)

    def test_successful_cancellation_is_explicitly_announced(self):
        self.assertIn('"Reserva anulada con éxito"', SOURCE)
        self.assertIn('self._announce("Reserva anulada con éxito. La anulación fue verificada por CNRT.")', SOURCE)


    def test_search_screen_has_clear_data_alt_l(self):
        self.assertIn('label="&Limpiar datos"', SOURCE)
        self.assertIn('name="Limpiar datos de búsqueda"', SOURCE)
        self.assertIn('clear.Bind(wx.EVT_BUTTON, self.on_clear_search_fields)', SOURCE)
        self.assertIn('def on_clear_search_fields(self, event=None):', SOURCE)

    def test_clear_search_data_empties_origin_destination_and_all_date_editors(self):
        self.assertIn('combo.ChangeValue("")', SOURCE)
        self.assertIn('for prefix in ("travel", "from", "to"):', SOURCE)
        self.assertIn('self._clear_date_editor(prefix)', SOURCE)
        self.assertIn('text_ctrl.ChangeValue("")', SOURCE)
        self.assertIn('control.SetSelection(wx.NOT_FOUND)', SOURCE)
        self.assertIn('self.origin_combo.SetFocus()', SOURCE)
        self.assertIn('Origen, destino y fechas quedaron vacíos.', SOURCE)

    def test_results_have_alt_p_back_to_search_and_menu(self):
        self.assertIn('label="Volver a buscar &pasajes"', SOURCE)
        self.assertIn('name="Volver a buscar pasajes"', SOURCE)
        self.assertIn('again.Bind(wx.EVT_BUTTON, self._return_to_search)', SOURCE)
        self.assertIn('label="Volver al &menú"', SOURCE)
        self.assertNotIn('label="Nueva búsqueda"', SOURCE)

    def test_back_from_results_restores_the_previous_search(self):
        self.assertIn('self._last_search_form: dict | None = None', SOURCE)
        self.assertIn('def _remember_search_form(self):', SOURCE)
        self.assertIn('"origin": self.selected_origin', SOURCE)
        self.assertIn('"destination": self.selected_destination', SOURCE)
        self.assertIn('"travel_date": self.travel_date.GetValue()', SOURCE)
        self.assertIn('"from_date": self.from_date.GetValue()', SOURCE)
        self.assertIn('"to_date": self.to_date.GetValue()', SOURCE)
        self.assertIn('self._remember_search_form()', SOURCE)
        self.assertIn('def _return_to_search(self, event=None):', SOURCE)
        self.assertIn('self._show_search(restore_previous=True)', SOURCE)
        self.assertIn('saved_search = self._last_search_form if restore_previous else None', SOURCE)
        self.assertIn('self._restore_search_form(saved_search)', SOURCE)
        self.assertIn('self._last_search_form = None', SOURCE)

    def test_two_passages_expose_companion_fields_and_secure_remember_option(self):
        self.assertIn('"Datos del acompañante"', SOURCE)
        self.assertIn('name="Número de documento del acompañante"', SOURCE)
        self.assertIn('name="Apellido del acompañante"', SOURCE)
        self.assertIn('name="Nombre del acompañante"', SOURCE)
        self.assertIn('name="Recordar datos del acompañante"', SOURCE)
        self.assertIn('label="Recordar datos del acompañante"', SOURCE)
        self.assertNotIn("Recordar datos del acompañante de forma cifrada en este usuario de Windows", SOURCE)
        self.assertIn('self.companion_store.save(', SOURCE)
        self.assertIn('self.companion_store.clear()', SOURCE)
        self.assertIn('companion = Companion(', SOURCE)

    def test_unavailable_result_cannot_be_reserved(self):
        self.assertIn('if not selected.available:', SOURCE)
        self.assertIn('"Servicio no disponible"', SOURCE)
        self.assertIn('no puede reservarse', SOURCE)

    def test_secondary_views_keep_a_meaningful_back_path(self):
        self.assertGreaterEqual(SOURCE.count('label="Volver a &resultados"'), 2)
        self.assertIn('back.Bind(wx.EVT_BUTTON, self._return_to_results_from_confirmation)', SOURCE)
        self.assertIn('def _return_to_results_from_confirmation(self, event=None):', SOURCE)
        self.assertIn('label="Volver al &menú"', SOURCE)

    def test_navigation_restores_focus_to_an_actionable_control(self):
        self.assertIn('first_button.SetFocus()', SOURCE)
        self.assertIn('again.SetFocus()', SOURCE)
        self.assertIn('refresh.SetFocus()', SOURCE)
        self.assertIn('search.SetFocus()', SOURCE)

    def test_clear_during_active_scan_discards_stale_results(self):
        self.assertIn('self._discard_scan_result = True', SOURCE)
        self.assertIn('self.scan_cancel_event.set()', SOURCE)
        self.assertIn('if self._discard_scan_result:', SOURCE)


    def test_visual_header_uses_meaningful_accessible_name_instead_of_generic_label(self):
        self.assertIn('def _heading(self, text: str, accessible_text: str | None = None):', SOURCE)
        self.assertIn('header = wx.Panel(self.content, name=spoken)', SOURCE)
        self.assertIn('header._pasajes_accesibles_cnrt_visual_header = True', SOURCE)
        self.assertIn('getattr(child, "_pasajes_accesibles_cnrt_visual_header", False)', SOURCE)
        self.assertNotIn('name="Encabezado visual"', SOURCE)
        self.assertIn('"Reserva, consulta y gestión accesible de pasajes",', SOURCE)


    def test_visible_product_name_is_pasajes_accesibles_cnrt(self):
        self.assertIn('title="Pasajes Accesibles CNRT"', SOURCE)
        self.assertIn('"Pasajes Accesibles CNRT",\n            "Reserva, consulta y gestión accesible de pasajes",', SOURCE)
        self.assertIn('"Acerca de Pasajes Accesibles CNRT"', SOURCE)

    def test_help_menu_exposes_about_and_contact_shortcuts(self):
        self.assertIn('menu_bar.Append(help_menu, "A&yuda")', SOURCE)
        self.assertIn('"&Acerca de\\tAlt+A"', SOURCE)
        self.assertIn('"Contáctate &conmigo\\tAlt+C"', SOURCE)
        self.assertIn('self.Bind(wx.EVT_MENU, self._show_about, about)', SOURCE)
        self.assertIn('self.Bind(wx.EVT_MENU, self._contact_me, contact)', SOURCE)
        self.assertIn('"&Privacidad y estadísticas"', SOURCE)
        self.assertIn('self.Bind(wx.EVT_MENU, self._manage_telemetry_consent, privacy)', SOURCE)

    def test_about_text_and_contact_address_are_preserved(self):
        self.assertIn('Pasajes Accesibles CNRT es una aplicación independiente (no oficial)', SOURCE)
        self.assertIn('Lo que sí podés hacer con el software:', SOURCE)
        self.assertIn('Lo que no podés hacer con el programa:', SOURCE)
        self.assertIn('Licencia: PolyForm Noncommercial 1.0.0.', SOURCE)
        self.assertIn('© Copyright 2026, Martín Ortiz, derechos reservados.', SOURCE)
        self.assertIn('mailto:martinortiz4362@gmail.com', SOURCE)
        self.assertIn('wx.LaunchDefaultBrowser(mailto)', SOURCE)

    def test_visual_theme_keeps_native_controls_and_adds_accessible_colour_roles(self):
        self.assertIn('COLOR_BG = wx.Colour(245, 247, 250)', SOURCE)
        self.assertIn('COLOR_MUTED = wx.Colour(71, 85, 105)', SOURCE)
        self.assertIn('COLOR_PRIMARY = wx.Colour(37, 99, 235)', SOURCE)
        self.assertIn('COLOR_DANGER = wx.Colour(153, 27, 27)', SOURCE)
        self.assertIn('def _style_button(self, button: wx.Button, role: str = "secondary"):', SOURCE)
        self.assertIn('self._style_button(self.request_cancel_button, "danger")', SOURCE)
        self.assertIn('self._set_status_visual(message)', SOURCE)
        self.assertIn('wx.Button(', SOURCE)
        self.assertIn('wx.ComboBox(', SOURCE)
        self.assertIn('wx.RadioButton(', SOURCE)

    def test_low_vision_mode_supports_system_contrast_and_text_up_to_200_percent(self):
        self.assertIn('def _windows_high_contrast_enabled() -> bool:', SOURCE)
        self.assertIn('SPI_GETHIGHCONTRAST = 0x0042', SOURCE)
        self.assertIn('self.Bind(wx.EVT_SYS_COLOUR_CHANGED, self.on_system_colour_changed)', SOURCE)
        self.assertIn('wx.SystemSettings.GetColour', SOURCE)
        self.assertIn('self.text_scale = min(2.0, max(1.0', SOURCE)
        self.assertIn('self._change_text_scale(0.25)', SOURCE)
        self.assertIn('self._change_text_scale(-0.25)', SOURCE)
        self.assertIn('self._set_text_scale(1.0)', SOURCE)
        self.assertIn('self.visual_config.Write("visual/text_scale"', SOURCE)
        self.assertIn('Tamaño de texto actual:', SOURCE)

    def test_low_vision_layout_reflows_and_status_does_not_rely_on_colour_alone(self):
        self.assertIn('self.content = wx.ScrolledWindow(', SOURCE)
        self.assertIn('wx.WrapSizer(wx.HORIZONTAL)', SOURCE)
        self.assertIn('max(44, round(44 * self.text_scale))', SOURCE)
        self.assertIn('self.status_label.SetLabel(f"Estado — {role}")', SOURCE)
        self.assertIn('role = "Éxito"', SOURCE)
        self.assertIn('role = "Error"', SOURCE)
        self.assertIn('role = "Aviso"', SOURCE)
        self.assertNotIn('wx.EVT_SET_FOCUS', SOURCE)



if __name__ == "__main__":
    unittest.main()
