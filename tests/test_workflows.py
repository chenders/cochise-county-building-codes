#!/usr/bin/env python3
"""Tests for GitHub workflow configuration to ensure professional styling."""

from pathlib import Path
import pytest
import yaml


class TestReleaseWorkflow:
    """Test release.yml workflow configuration."""

    @pytest.fixture
    def release_workflow(self):
        """Load the release workflow YAML.

        If the workflow file doesn't exist, this fixture will fail with
        FileNotFoundError, which is sufficient validation.
        """
        workflow_path = Path(__file__).parent.parent / '.github' / 'workflows' / 'release.yml'
        return yaml.safe_load(workflow_path.read_text(encoding='utf-8'))

    def test_workflow_structure(self, release_workflow):
        """Release workflow should have valid structure."""
        assert release_workflow is not None, "Failed to load release.yml workflow"
        assert 'jobs' in release_workflow, "release.yml must define jobs"
        assert 'build-release' in release_workflow['jobs'], \
            "release.yml must have a 'build-release' job"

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
        css_path = Path(__file__).parent.parent / 'src' / 'styles' / 'weasyprint_style.css'
        assert css_path.exists(), \
            "src/styles/weasyprint_style.css must exist for styling to work"

    def test_css_has_page_setup(self):
        """CSS must include @page rules for professional PDF layout.

        Note: This test assumes the CSS file exists. File existence is
        validated by test_css_file_exists().
        """
        css_path = Path(__file__).parent.parent / 'src' / 'styles' / 'weasyprint_style.css'

        # Read CSS file (will fail if file doesn't exist, which is correct)
        css_content = css_path.read_text(encoding='utf-8')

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

    def test_build_workflow_structure(self):
        """Build workflow should have valid structure."""
        workflow_path = Path(__file__).parent.parent / '.github' / 'workflows' / 'build.yml'

        # Load and validate workflow structure
        content = yaml.safe_load(workflow_path.read_text(encoding='utf-8'))
        assert content is not None, "build.yml should contain valid YAML"
        assert 'jobs' in content, "build.yml should define jobs"
        assert len(content['jobs']) > 0, "build.yml should have at least one job"
