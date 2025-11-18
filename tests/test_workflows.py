#!/usr/bin/env python3
"""Tests for GitHub workflow configuration to ensure professional styling."""

import os
import pytest
import yaml


class TestReleaseWorkflow:
    """Test release.yml workflow configuration."""

    @pytest.fixture
    def release_workflow(self):
        """Load the release workflow YAML."""
        workflow_path = os.path.join(
            os.path.dirname(__file__), '..', '.github', 'workflows', 'release.yml'
        )
        with open(workflow_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def test_workflow_exists(self):
        """Release workflow file should exist."""
        workflow_path = os.path.join(
            os.path.dirname(__file__), '..', '.github', 'workflows', 'release.yml'
        )
        assert os.path.exists(workflow_path), "release.yml workflow not found"

    def test_html_generation_includes_css(self, release_workflow):
        """HTML generation step must include CSS stylesheet for professional styling.

        This test prevents regression where PDFs lack professional formatting
        because the HTML generation step omits the CSS reference.
        """
        # Find the build-release job
        jobs = release_workflow.get('jobs', {})
        build_job = jobs.get('build-release', {})
        steps = build_job.get('steps', [])

        # Find the HTML generation step
        html_step = None
        for step in steps:
            if step.get('name') == 'Generate HTML documents':
                html_step = step
                break

        assert html_step is not None, "Generate HTML documents step not found in workflow"

        # Get the run script
        run_script = html_step.get('run', '')

        # Critical check: Must include CSS reference
        assert '--css=src/styles/weasyprint_style.css' in run_script, \
            "HTML generation must include --css=src/styles/weasyprint_style.css for professional styling"

        # Critical check: Must embed resources
        assert '--embed-resources' in run_script, \
            "HTML generation must include --embed-resources to embed CSS in HTML"

    def test_html_generation_has_toc(self, release_workflow):
        """HTML generation should include table of contents."""
        jobs = release_workflow.get('jobs', {})
        build_job = jobs.get('build-release', {})
        steps = build_job.get('steps', [])

        html_step = None
        for step in steps:
            if step.get('name') == 'Generate HTML documents':
                html_step = step
                break

        assert html_step is not None, \
            "Generate HTML documents step not found in workflow"

        run_script = html_step.get('run', '')

        assert '--toc' in run_script, \
            "HTML generation should include table of contents"

    def test_pdf_generation_uses_weasyprint(self, release_workflow):
        """PDF generation should use WeasyPrint."""
        jobs = release_workflow.get('jobs', {})
        build_job = jobs.get('build-release', {})
        steps = build_job.get('steps', [])

        pdf_step = None
        for step in steps:
            if step.get('name') == 'Generate PDF documents':
                pdf_step = step
                break

        assert pdf_step is not None, "Generate PDF documents step not found in workflow"
        run_script = pdf_step.get('run', '')

        assert 'weasyprint' in run_script.lower(), \
            "PDF generation should use WeasyPrint"

    def test_release_workflow_installs_weasyprint(self, release_workflow):
        """Release workflow should install WeasyPrint via pip.

        Note: WeasyPrint is installed via pip (not Poetry) in the workflow
        because it requires system dependencies that are installed separately.
        """
        jobs = release_workflow.get('jobs', {})
        build_job = jobs.get('build-release', {})
        steps = build_job.get('steps', [])

        # Find the Python dependencies installation step
        install_step = None
        for step in steps:
            if step.get('name') == 'Install Python dependencies':
                install_step = step
                break

        assert install_step is not None, \
            "Install Python dependencies step not found in workflow"

        run_script = install_step.get('run', '')

        # Check that WeasyPrint is installed via pip (not Poetry)
        assert 'pip install weasyprint' in run_script, \
            "WeasyPrint must be installed via pip in the 'Install Python dependencies' step"

    def test_css_file_exists(self):
        """The CSS file referenced in workflow must exist."""
        css_path = os.path.join(
            os.path.dirname(__file__), '..', 'src', 'styles', 'weasyprint_style.css'
        )
        assert os.path.exists(css_path), \
            "src/styles/weasyprint_style.css must exist for styling to work"

    def test_css_has_page_setup(self):
        """CSS must include @page rules for professional PDF layout.

        Note: This test assumes the CSS file exists. File existence is
        validated by test_css_file_exists().
        """
        css_path = os.path.join(
            os.path.dirname(__file__), '..', 'src', 'styles', 'weasyprint_style.css'
        )

        # Read CSS file (will fail if file doesn't exist, which is correct)
        with open(css_path, 'r', encoding='utf-8') as f:
            css_content = f.read()

        # Check for essential @page elements
        assert '@page' in css_content, "CSS must include @page rule"
        assert '@top-left' in css_content or '@top-right' in css_content, \
            "CSS should include page headers"
        assert '@bottom-left' in css_content or '@bottom-right' in css_content, \
            "CSS should include page footers"
        assert 'counter(page)' in css_content, \
            "CSS should include page numbers"


class TestBuildWorkflow:
    """Test build.yml workflow configuration."""

    def test_build_workflow_exists(self):
        """Build workflow file should exist."""
        workflow_path = os.path.join(
            os.path.dirname(__file__), '..', '.github', 'workflows', 'build.yml'
        )
        # This test is optional - build.yml may or may not exist
        if os.path.exists(workflow_path):
            with open(workflow_path, 'r', encoding='utf-8') as f:
                content = yaml.safe_load(f)
            assert content is not None
