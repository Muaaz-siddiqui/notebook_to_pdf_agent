import json
import base64
from pathlib import Path
from typing import Dict, List, Any
from langchain.tools import tool
from io import BytesIO
from PIL import Image

# Tool 1: Parse the Jupyter Notebook
@tool
def parse_notebook(notebook_path: str) -> str:
    """
    Parse a Jupyter Notebook (.ipynb) file and extract its structure.
    
    Args:
        notebook_path: Path to the .ipynb file
    
    Returns:
        A JSON string containing the parsed notebook structure with cells
    """
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            notebook_data = json.load(f)
        
        # Extract cells from the notebook
        cells = notebook_data.get('cells', [])
        
        parsed_cells = []
        for idx, cell in enumerate(cells):
            cell_info = {
                'index': idx,
                'cell_type': cell.get('cell_type'),
                'source': ''.join(cell.get('source', [])),
            }
            
            # If it's a code cell, extract outputs too
            if cell_info['cell_type'] == 'code':
                outputs = cell.get('outputs', [])
                cell_info['outputs'] = []
                
                for output in outputs:
                    output_data = {
                        'output_type': output.get('output_type')
                    }
                    
                    # Handle different output types
                    if output.get('output_type') == 'stream':
                        output_data['text'] = ''.join(output.get('text', []))
                    
                    elif output.get('output_type') in ['execute_result', 'display_data']:
                        data = output.get('data', {})
                        if 'text/plain' in data:
                            output_data['text'] = ''.join(data['text/plain'])
                        if 'image/png' in data:
                            output_data['image'] = data['image/png']
                    
                    elif output.get('output_type') == 'error':
                        output_data['error'] = {
                            'ename': output.get('ename'),
                            'evalue': output.get('evalue'),
                            'traceback': output.get('traceback', [])
                        }
                    
                    cell_info['outputs'].append(output_data)
            
            parsed_cells.append(cell_info)
        
        result = {
            'notebook_path': notebook_path,
            'total_cells': len(parsed_cells),
            'cells': parsed_cells
        }
        
        return json.dumps(result, indent=2)
    
    except Exception as e:
        return f"Error parsing notebook: {str(e)}"


# Tool 2: Analyze the notebook structure
@tool
def analyze_notebook_structure(parsed_notebook_json: str) -> str:
    """
    Analyze the parsed notebook structure and provide a summary.
    
    Args:
        parsed_notebook_json: JSON string from parse_notebook tool
    
    Returns:
        A summary of the notebook structure
    """
    try:
        data = json.loads(parsed_notebook_json)
        cells = data.get('cells', [])
        
        markdown_count = sum(1 for c in cells if c['cell_type'] == 'markdown')
        code_count = sum(1 for c in cells if c['cell_type'] == 'code')
        
        # Count outputs
        total_outputs = 0
        image_outputs = 0
        error_outputs = 0
        
        for cell in cells:
            if cell['cell_type'] == 'code':
                outputs = cell.get('outputs', [])
                total_outputs += len(outputs)
                image_outputs += sum(1 for o in outputs if 'image' in o)
                error_outputs += sum(1 for o in outputs if o.get('output_type') == 'error')
        
        summary = f"""
Notebook Analysis:
- Total Cells: {data['total_cells']}
- Markdown Cells: {markdown_count}
- Code Cells: {code_count}
- Total Outputs: {total_outputs}
- Image Outputs: {image_outputs}
- Error Outputs: {error_outputs}
"""
        return summary
    
    except Exception as e:
        return f"Error analyzing notebook: {str(e)}"


# Tool 3: Generate PDF from parsed notebook
@tool
def generate_pdf(parsed_notebook_json: str, output_path: str = "output.pdf") -> str:
    """
    Generate a professional PDF from the parsed notebook data.
    
    Args:
        parsed_notebook_json: JSON string from parse_notebook tool
        output_path: Path where the PDF should be saved
    
    Returns:
        Success message with the path to generated PDF
    """
    try:
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, PageBreak,
            Table, TableStyle, Image as RLImage, Preformatted
        )
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
        from pygments import highlight
        from pygments.lexers import PythonLexer
        from pygments.formatters import HtmlFormatter
        import markdown2
        
        data = json.loads(parsed_notebook_json)
        cells = data.get('cells', [])
        
        # Create PDF
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495E'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        code_style = ParagraphStyle(
            'Code',
            parent=styles['Code'],
            fontSize=9,
            leftIndent=20,
            rightIndent=20,
            spaceAfter=10,
            spaceBefore=10,
            backColor=colors.HexColor('#F8F9FA'),
            borderColor=colors.HexColor('#DEE2E6'),
            borderWidth=1,
            borderPadding=10
        )
        
        output_style = ParagraphStyle(
            'Output',
            parent=styles['Code'],
            fontSize=9,
            leftIndent=20,
            rightIndent=20,
            spaceAfter=10,
            spaceBefore=5,
            backColor=colors.HexColor('#FFFEF7'),
            borderColor=colors.HexColor('#FFC107'),
            borderWidth=1,
            borderPadding=10
        )
        
        # Title
        story.append(Paragraph("Jupyter Notebook Report", title_style))
        story.append(Spacer(1, 0.3 * inch))
        
        # Process each cell
        for cell in cells:
            cell_type = cell.get('cell_type')
            source = cell.get('source', '')
            
            if cell_type == 'markdown' and source.strip():
                # Convert markdown to HTML then to PDF
                html_content = markdown2.markdown(source)
                # Simple parsing for headings
                if source.startswith('#'):
                    story.append(Paragraph(source.lstrip('#').strip(), heading_style))
                else:
                    # For regular markdown, create paragraphs
                    for line in source.split('\n'):
                        if line.strip():
                            story.append(Paragraph(line, styles['Normal']))
                story.append(Spacer(1, 0.1 * inch))
            
            elif cell_type == 'code' and source.strip():
                # Add code header
                story.append(Paragraph("<b>Code:</b>", styles['Normal']))
                
                # Add code with basic formatting
                code_lines = source.split('\n')
                code_text = '<br/>'.join(code_lines)
                code_para = Preformatted(source, code_style)
                story.append(code_para)
                
                # Process outputs
                outputs = cell.get('outputs', [])
                for output in outputs:
                    if 'text' in output:
                        story.append(Paragraph("<b>Output:</b>", styles['Normal']))
                        output_text = output['text']
                        output_para = Preformatted(output_text, output_style)
                        story.append(output_para)
                    
                    if 'image' in output:
                        # Decode base64 image
                        img_data = base64.b64decode(output['image'])
                        img = BytesIO(img_data)
                        
                        # Add image to PDF
                        rl_img = RLImage(img, width=4*inch, height=3*inch)
                        story.append(rl_img)
                        story.append(Spacer(1, 0.2 * inch))
                    
                    if 'error' in output:
                        error_info = output['error']
                        error_text = f"Error: {error_info.get('ename')}: {error_info.get('evalue')}"
                        error_para = Paragraph(f"<font color='red'><b>{error_text}</b></font>", styles['Normal'])
                        story.append(error_para)
                
                story.append(Spacer(1, 0.2 * inch))
        
        # Build PDF
        doc.build(story)
        
        return f"PDF successfully generated at: {output_path}"
    
    except Exception as e:
        return f"Error generating PDF: {str(e)}"