from fpdf import FPDF
import os

class CapacityReportPDF(FPDF):
    def header(self):
        self.set_font("helvetica", "B", 16)
        self.cell(0, 10, "PT Capacity Planning & Executive Opportunity Report", border=False, ln=1, align="C")
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def chapter_title(self, title):
        self.set_font("helvetica", "B", 14)
        self.set_fill_color(230, 230, 230)
        self.cell(0, 10, title, ln=1, fill=True)
        self.ln(4)

    def chapter_body(self, text):
        self.set_font("helvetica", "", 12)
        self.multi_cell(0, 8, text)
        self.ln()

    def add_metric(self, label, value):
        self.set_font("helvetica", "B", 12)
        self.cell(60, 8, f"{label}:", ln=0)
        self.set_font("helvetica", "", 12)
        self.cell(0, 8, str(value), ln=1)

def generate_pdf_report(project_id, analyses, charts, output_filename="capacity_report.pdf", synced=False):
    """
    Generates a multi-model executive report.
    analyses: List of analysis dictionaries.
    charts: Dict mapping model_id to (rpm_chart_path, tpm_chart_path).
    synced: Bool indicating if rates were recently synced from documentation.
    """
    pdf = CapacityReportPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # 1. Executive Project Summary
    pdf.chapter_title(f"Project Overview: {project_id}")
    source_info = "Official Documentation (Synced)" if synced else "Local Built-in Profiles"
    pdf.chapter_body(
        f"This executive report provides a consolidated view of Provisioned Throughput (PT) "
        f"utilization and capacity recommendations for all active models in project '{project_id}'. "
        f"Model weights and burndown rates are sourced from: {source_info}."
    )
    
    # Summary Table (unchanged)
    pdf.set_font("helvetica", "B", 10)
    pdf.set_fill_color(200, 220, 255)
    pdf.cell(50, 10, "Model", 1, 0, 'C', True)
    pdf.cell(25, 10, "Peak RPM", 1, 0, 'C', True)
    pdf.cell(25, 10, "Peak TPM", 1, 0, 'C', True)
    pdf.cell(25, 10, "429 Errs", 1, 0, 'C', True)
    pdf.cell(20, 10, "GSUs", 1, 0, 'C', True)
    pdf.cell(45, 10, "Strategy", 1, 1, 'C', True)
    
    pdf.set_font("helvetica", "", 9)
    for analysis in analyses:
        pdf.cell(50, 10, analysis['model_id'], 1)
        pdf.cell(25, 10, f"{analysis['peak_rpm']:.1f}", 1, 0, 'C')
        pdf.cell(25, 10, f"{analysis['peak_tpm'] / 1000:.1f}k", 1, 0, 'C')
        err_val = int(analysis.get('total_429s', 0))
        pdf.set_text_color(190, 0, 0) if err_val > 0 else pdf.set_text_color(0, 0, 0)
        pdf.cell(25, 10, str(err_val), 1, 0, 'C')
        pdf.set_text_color(0, 0, 0)
        pdf.cell(20, 10, str(analysis['required_gsus']), 1, 0, 'C')
        pdf.cell(45, 10, analysis['strategy'], 1, 1, 'C')
    
    pdf.ln(10)
    
    # 2. Detailed Breakdowns
    for analysis in analyses:
        m_id = analysis['model_id']
        pdf.add_page()
        pdf.chapter_title(f"Model Detail: {m_id}")
        
        pdf.add_metric("Peak RPM", f"{analysis['peak_rpm']:.2f}")
        pdf.add_metric("Peak TPM (Input + Output)", f"{analysis['peak_tpm']:.0f}")
        pdf.add_metric("Avg RPM", f"{analysis['avg_rpm']:.2f}")
        pdf.add_metric("Spikiness Ratio", f"{analysis['spikiness_ratio']:.2f}")
        
        total_429s = int(analysis.get('total_429s', 0))
        if total_429s > 0:
            pdf.set_text_color(190, 0, 0)
            pdf.add_metric("Total 429 Errors", str(total_429s))
            pdf.set_text_color(0, 0, 0)
        
        pdf.ln(5)
        
        pdf.chapter_title("GSU Calculation Breakdown")
        
        # Breakdown of weights
        pdf.add_metric("TPM Calculation", 
            f"(Peak_In_TPM * {analysis['input_burndown']} + Peak_Out_TPM * {analysis['output_burndown']}) / 60")
        pdf.add_metric("Token Result", f"{analysis['peak_in_tpm']:.0f}* {analysis['input_burndown']} + {analysis['peak_out_tpm']:.0f}* {analysis['output_burndown']} / 60 = {((analysis['peak_in_tpm'] * analysis['input_burndown']) + (analysis['peak_out_tpm'] * analysis['output_burndown']))/60:.2f} TPS")
        pdf.add_metric("Throughput (TPS) / GSU", str(analysis['tps_per_gsu']))
        pdf.add_metric("TPM Constraint", f"{analysis['gsu_by_tpm']:.2f} GSUs")
        pdf.ln(2)
        pdf.add_metric("RPM / GSU", str(analysis['rpm_weight']))
        pdf.add_metric("RPM Constraint", f"{analysis['peak_rpm']:.1f} / {analysis['rpm_weight']} = {analysis['gsu_by_rpm']:.2f} GSUs")
        pdf.add_metric("Limiting Factor", "RPM" if analysis['gsu_by_rpm'] > analysis['gsu_by_tpm'] else "TPM")
        pdf.ln(5)
        
        if total_429s > 0:
            pdf.chapter_title("Error Analysis")
            pdf.chapter_body(
                f"Significant blockage detected for {m_id}. The project encountered {total_429s} "
                f"quota-exceeded (429) errors in the analysis window. This indicates that current shared "
                f"quota is insufficient for the workload requirements."
            )
            pdf.ln(5)

        pdf.chapter_title("Recommendation")
        pdf.set_font("helvetica", "B", 12)
        if analysis['strategy'] == "Critical Blockage":
            pdf.set_text_color(190, 0, 0)
        pdf.multi_cell(0, 8, analysis['recommendation'])
        pdf.set_text_color(0, 0, 0)
        pdf.ln(5)
        
        # Charts for this model
        rpm_path, tpm_path = charts.get(m_id, (None, None))
        if rpm_path and os.path.exists(rpm_path):
            pdf.image(rpm_path, x=10, w=180)
            pdf.ln(5)
        if tpm_path and os.path.exists(tpm_path):
            # Check if image will fit or needs new page
            if pdf.get_y() > 220:
                pdf.add_page()
            pdf.image(tpm_path, x=10, w=180)
    
    pdf.output(output_filename)
    return output_filename
