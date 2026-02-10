import os
import sys
sys.path.insert(0, os.path.abspath('../../'))

# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'autocast'
copyright = '2026, Marc Benedi'
author = 'Marc Benedi'
release = '1.0.1'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    'sphinx.ext.autodoc',      # Generates docs from docstrings
    'sphinx.ext.viewcode',     # Adds links to source code
    'sphinx.ext.napoleon',     # Supports Google/NumPy style docstrings
    'myst_parser',            # Enables Markdown support (optional, for .md files)
    'sphinxcontrib.mermaid',     # Enables Mermaid diagrams (optional)
]

templates_path = ['_templates']
exclude_patterns = []

autodoc_mock_imports = ["numpy", "open3d", "torch", "omegaconf"] 

myst_heading_anchors = 3


# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'sphinx_rtd_theme' # 'alabaster'
html_static_path = ['_static']
html_css_files = [
    'custom.css',
]

# -- Custom setup to ensure all casts_*.py files are imported for autodoc -----------------------------
import glob
import os

def generate_casts_rst(app):
    print("\n[Auto-Gen] Starting cast generation with Mermaid Graph...")
    
    # [Setup Paths - same as before]
    conf_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(conf_dir, '../../')) 
    package_dir = os.path.join(project_root, 'autocast')
    output_file = os.path.join(conf_dir, 'casts.rst')
    search_pattern = os.path.join(package_dir, 'casts_*.py')
    cast_files = glob.glob(search_pattern)

    # 1. Start the RST content
    content = [
        "Supported Casts",
        "===============",
        "",
        "This page lists all automatically detected casting modules.",
        "",
        "Type Graph",
        "----------",
        "The following graph shows all registered casting paths available in the library.",
        ""
    ]

    # 2. Collect ALL casts for the graph
    all_casts = []
    file_specific_content = []

    for file_path in sorted(cast_files):
        filename = os.path.basename(file_path)
        module_name = f"autocast.{filename[:-3]}"
        title = filename[:-3].replace('_', ' ').title()
        
        # Get casts for this file
        detected_casts = get_casts_from_file(file_path)
        all_casts.extend(detected_casts)

        # Build the text section for this file (we store it to append LATER)
        file_section = []
        file_section.append(title)
        file_section.append("-" * len(title))
        file_section.append(f".. automodule:: {module_name}")
        file_section.append("   :no-members:")
        file_section.append("")
        
        if detected_casts:
            file_section.append("**Registered Casts:**")
            file_section.append("")
            file_section.append(".. list-table::")
            file_section.append("   :widths: 40 10 40")
            file_section.append("   :header-rows: 1")
            file_section.append("")
            file_section.append("   * - Source")
            file_section.append("     - ->")
            file_section.append("     - Target")
            for src, dst in detected_casts:
                # Sanitize for table
                s = src.replace('\n', ' ')
                d = dst.replace('\n', ' ')
                file_section.append(f"   * - ``{s}``")
                file_section.append("     - ->")
                file_section.append(f"     - ``{d}``")
            file_section.append("")
        
        file_section.append("---")
        file_section.append("")
        file_specific_content.extend(file_section)

    # 3. Build the Mermaid Graph
    if all_casts:
        content.append(".. mermaid::")
        content.append("")
        content.append("   graph LR")  # Left-to-Right graph
        
        unique_links = set()
        for src, dst in all_casts:
            # Clean up names for Mermaid IDs (no dots, spaces, special chars)
            # We keep the original name for the Label [bracketed]
            s_clean = src.replace('.', '_').replace(' ', '').replace('(', '').replace(')', '')
            d_clean = dst.replace('.', '_').replace(' ', '').replace('(', '').replace(')', '')
            
            # clean up labels slightly so they aren't too long
            # s_label = src.split('.')[-1]  # just 'ListConfig', not 'omegaconf...ListConfig'
            # d_label = dst.split('.')[-1]
            s_label = src
            d_label = dst

            link = f"      {s_clean}[{s_label}] --> {d_clean}[{d_label}]"
            unique_links.add(link)
        
        content.extend(sorted(list(unique_links)))
        content.append("")

    # 4. Append the file sections we built earlier
    content.extend(file_specific_content)

    with open(output_file, 'w') as f:
        f.write('\n'.join(content))
        
    print(f"[Auto-Gen] Generated casts.rst with a graph of {len(all_casts)} edges.")


# 6. Hook this function into Sphinx
def setup(app):
    app.connect('builder-inited', generate_casts_rst)
    
    
    
    
    
    
# - Custom script to find the add_casts

import ast
import glob
import os

def get_casts_from_file(file_path):
    """
    Parses a python file to find:
    1. add_acast(source, target, ...)
    2. add_acast_if_supported(lib1, lib2, t1, t2, ...)
    3. @acaster(source, target)
    """
    with open(file_path, "r", encoding="utf-8") as f:
        try:
            tree = ast.parse(f.read())
        except SyntaxError:
            return []

    casts = []
    
    for node in ast.walk(tree):
        # -------------------------------------------------
        # Case A: Function Calls (add_acast, add_acast_if_supported)
        # -------------------------------------------------
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            
            # Pattern 1: add_acast(source, target, func)
            if node.func.id == "add_acast":
                try:
                    src = ast.unparse(node.args[0])
                    dst = ast.unparse(node.args[1])
                    casts.append((src, dst))
                except IndexError: pass

            # Pattern 2: add_acast_if_supported(lib1, lib2, t1, t2, func)
            elif node.func.id == "add_acast_if_supported":
                try:
                    # Arg structure: (lib1, lib2, t1, t2, func)
                    # We want to display: lib1.t1 -> lib2.t2
                    lib1 = ast.unparse(node.args[0]).strip('"\'') # Remove quotes if string
                    lib2 = ast.unparse(node.args[1]).strip('"\'')
                    t1 = ast.unparse(node.args[2]).strip('"\'')
                    t2 = ast.unparse(node.args[3]).strip('"\'')
                    
                    src = f"{lib1}.{t1}"
                    dst = f"{lib2}.{t2}"
                    casts.append((src, dst))
                except IndexError: pass

        # -------------------------------------------------
        # Case B: Decorators (@acaster)
        # -------------------------------------------------
        elif isinstance(node, ast.FunctionDef):
            for decorator in node.decorator_list:
                # Check if decorator is a call (e.g., @acaster(...))
                if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Name):
                    if decorator.func.id == "acaster":
                        try:
                            src = ast.unparse(decorator.args[0])
                            dst = ast.unparse(decorator.args[1])
                            casts.append((src, dst))
                        except IndexError: pass

    return casts