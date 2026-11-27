"""
tests/test_design_system.py
Unit Test Suite for KISLAP Master Design System Foundation
"""

import unittest
import sys
import os
import plotly.graph_objects as go

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from design_system import (
    COLOR_DEEP_MIDNIGHT,
    COLOR_SLATE_NAVY,
    COLOR_DARK_STEEL_BLUE,
    COLOR_ELEVATED_PANELS,
    COLOR_MUTED_BLUE_GRAY,
    COLOR_CYAN,
    COLOR_TEAL,
    COLOR_VIOLET,
    COLOR_AMBER,
    COLOR_PRIMARY_TEXT,
    COLOR_SECONDARY_TEXT,
    KISLAP_PALETTE,
    TYPOGRAPHY_RULES,
    get_kislap_design_system_css,
    style_plotly_kislap,
    render_section_heading,
    render_info_panel,
    render_status_badge,
    render_data_source_tag,
    render_explanatory_note
)


class TestDesignSystem(unittest.TestCase):
    """Verifies KISLAP Design System tokens, typography, CSS, and UI components."""

    def test_palette_tokens(self):
        """Verifies that all prompt-specified color tokens are correctly defined."""
        self.assertEqual(COLOR_DEEP_MIDNIGHT, "#111827")
        self.assertEqual(COLOR_SLATE_NAVY, "#17243A")
        self.assertEqual(COLOR_DARK_STEEL_BLUE, "#20334D")
        self.assertEqual(COLOR_ELEVATED_PANELS, "#26364D")
        self.assertEqual(COLOR_MUTED_BLUE_GRAY, "#34465E")
        self.assertEqual(COLOR_CYAN, "#36C5E8")
        self.assertEqual(COLOR_TEAL, "#45C4B0")
        self.assertEqual(COLOR_VIOLET, "#9B8AFB")
        self.assertEqual(COLOR_AMBER, "#F4B942")
        self.assertEqual(COLOR_PRIMARY_TEXT, "#F8FAFC")
        self.assertEqual(COLOR_SECONDARY_TEXT, "#D1DCE8")

        # Verify dictionary completeness
        self.assertIn("deep_midnight", KISLAP_PALETTE)
        self.assertIn("cyan", KISLAP_PALETTE)
        self.assertIn("primary_text", KISLAP_PALETTE)

    def test_typography_rules(self):
        """Verifies typography hierarchy tokens exist."""
        required_keys = [
            "dashboard_title", "page_title", "section_heading",
            "kpi_value", "kpi_label", "chart_title", "body_text", "caption_metadata"
        ]
        for k in required_keys:
            self.assertIn(k, TYPOGRAPHY_RULES)
            self.assertIn("size", TYPOGRAPHY_RULES[k])
            self.assertIn("weight", TYPOGRAPHY_RULES[k])

    def test_get_kislap_design_system_css(self):
        """Verifies CSS string contains design tokens, media queries, and core classes."""
        css = get_kislap_design_system_css()
        self.assertIn("#111827", css)
        self.assertIn("#36C5E8", css)
        self.assertIn(".kpi-card", css)
        self.assertIn(".kislap-section-header", css)
        self.assertIn(".kislap-panel", css)
        self.assertIn("@media (max-width: 992px)", css)
        self.assertIn("@media (max-width: 640px)", css)

        # Base64 background injection test
        css_bg = get_kislap_design_system_css(substation_bg_base64="TEST_BASE64_BYTES")
        self.assertIn("TEST_BASE64_BYTES", css_bg)

    def test_style_plotly_kislap(self):
        """Verifies Plotly styling applies KISLAP palette and fonts."""
        fig = go.Figure(data=[go.Scatter(x=[1, 2, 3], y=[4, 5, 6])])
        styled_fig = style_plotly_kislap(fig, height=350)
        layout = styled_fig.layout
        self.assertEqual(layout.height, 350)
        self.assertIn("#36C5E8", layout.colorway)
        self.assertEqual(layout.font.color, "#F8FAFC")
        self.assertIn("Inter", layout.font.family)

    def test_render_section_heading(self):
        """Verifies section heading HTML rendering."""
        html = render_section_heading(
            title="Bulk Supply-Demand Balance",
            subtitle="Annual Coincident Peak & Capacity",
            badge="PGC §3.2.2",
            icon="⚡"
        )
        self.assertIn("Bulk Supply-Demand Balance", html)
        self.assertIn("Annual Coincident Peak & Capacity", html)
        self.assertIn("PGC §3.2.2", html)
        self.assertIn("⚡", html)
        self.assertIn("kislap-section-header", html)

    def test_render_info_panel(self):
        """Verifies information panel with variants."""
        html = render_info_panel(
            title="Transmission Wheeling Notice",
            content="Loss rates computed per ERC Resolution No. 12.",
            variant="warning",
            icon="⚠️",
            footer="Source: ERC Grid Bulletins"
        )
        self.assertIn("Transmission Wheeling Notice", html)
        self.assertIn("Loss rates computed", html)
        self.assertIn("#F4B942", html)  # Warning border accent
        self.assertIn("Source: ERC Grid Bulletins", html)

    def test_render_status_badge(self):
        """Verifies pill status badges."""
        badge = render_status_badge("Normal Grid", status="normal", pulse=True)
        self.assertIn("Normal Grid", badge)
        self.assertIn("kislap-badge", badge)
        self.assertIn("badge-normal", badge)

    def test_render_data_source_tag(self):
        """Verifies data provenance tag rendering."""
        tag = render_data_source_tag("DOE EPIMB", classification="Official Telemetry", coverage="2008–2025")
        self.assertIn("DOE EPIMB", tag)
        self.assertIn("Official Telemetry", tag)
        self.assertIn("2008–2025", tag)

    def test_render_explanatory_note(self):
        """Verifies explanatory note box."""
        note = render_explanatory_note(
            text="Operating reserve margin targets 25% above coincident peak demand.",
            note_type="compliance",
            title="Philippine Grid Code Compliance"
        )
        self.assertIn("Philippine Grid Code Compliance", note)
        self.assertIn("Operating reserve margin", note)

    def test_lucide_icon_engine_and_catalog(self):
        """Verifies Lucide outline icon dictionary, rendering, and master module mappings."""
        from design_system import (
            LUCIDE_ICONS,
            render_lucide_icon,
            MODULE_ICON_MAP,
            get_module_icon_meta,
            format_sidebar_nav_label
        )
        # Required Lucide icons from user specification
        required_icons = [
            "layout-dashboard", "activity", "chart-line", "trending-up",
            "triangle-alert", "map", "cloud-sun", "chart-no-axes-combined",
            "database", "flask-conical", "settings", "sliders", "building-2",
            "factory", "radio", "layers", "download", "search", "refresh-cw"
        ]
        for icon_key in required_icons:
            self.assertIn(icon_key, LUCIDE_ICONS, f"Missing required Lucide icon: {icon_key}")
            # Ensure SVG path is valid and non-empty
            self.assertGreater(len(LUCIDE_ICONS[icon_key]), 10)

        # Verify inline SVG renderer
        svg_html = render_lucide_icon("layout-dashboard", size=20, color="#36C5E8")
        self.assertIn('viewBox="0 0 24 24"', svg_html)
        self.assertIn('stroke="#36C5E8"', svg_html)
        self.assertIn('width="20"', svg_html)
        self.assertIn('class="kislap-icon kislap-icon-layout-dashboard"', svg_html)

        # Verify all 16 KISLAP pages are mapped
        self.assertEqual(len(MODULE_ICON_MAP), 16)
        for page_name, meta in MODULE_ICON_MAP.items():
            self.assertIn("lucide", meta)
            self.assertIn("material", meta)
            self.assertIn("clean_title", meta)
            self.assertIn(meta["lucide"], LUCIDE_ICONS)
            self.assertTrue(meta["material"].startswith(":material/"))

        # Verify sidebar label formatting
        formatted_label = format_sidebar_nav_label("📊 Executive Overview")
        self.assertEqual(formatted_label, ":material/dashboard:  Executive Overview")

    def test_custom_button_system_renderers_and_css(self):
        """Verifies custom primary, secondary, ghost, and icon-only button HTML generation and CSS tokens."""
        from design_system import (
            render_button_html,
            render_icon_button_html,
            get_kislap_design_system_css,
            COLOR_BTN_PRIMARY_BG,
            COLOR_BTN_PRIMARY_TEXT
        )
        # 1. Primary Button
        btn_prim = render_button_html("Deploy Model", icon="trending-up", variant="primary", size="lg")
        self.assertIn("kislap-btn-primary", btn_prim)
        self.assertIn("kislap-btn-lg", btn_prim)
        self.assertIn("Deploy Model", btn_prim)
        self.assertIn("kislap-icon-trending-up", btn_prim)

        # 2. Secondary Button
        btn_sec = render_button_html("Filter Telemetry", icon="sliders", variant="secondary", size="md")
        self.assertIn("kislap-btn-secondary", btn_sec)
        self.assertIn("Filter Telemetry", btn_sec)

        # 3. Ghost Button
        btn_ghost = render_button_html("Clear", variant="ghost", size="sm")
        self.assertIn("kislap-btn-ghost", btn_ghost)
        self.assertIn("kislap-btn-sm", btn_ghost)

        # 4. Icon-Only Button
        btn_icon = render_icon_button_html("search", tooltip="Global Search", variant="ghost")
        self.assertIn("kislap-btn-icon", btn_icon)
        self.assertIn('title="Global Search"', btn_icon)
        self.assertIn("kislap-icon-search", btn_icon)

        # 5. CSS Button Tokens & States Check
        css = get_kislap_design_system_css()
        self.assertIn(".kislap-btn-primary", css)
        self.assertIn(".kislap-btn-secondary", css)
        self.assertIn(".kislap-btn-ghost", css)
        self.assertIn(".kislap-btn-icon", css)
        self.assertIn('button[data-testid="baseButton-primary"]', css)
        self.assertIn('button[data-testid="baseButton-secondary"]', css)
        self.assertIn('div.stDownloadButton > button', css)
        self.assertIn('section[data-testid="stSidebar"] div[role="radiogroup"] label', css)
        self.assertIn('section[data-testid="stSidebar"] div[role="radiogroup"] div.e1dm8mpf4', css)


if __name__ == "__main__":
    unittest.main()
