import json
import os

def save_results(results, filename='report.json'):
    """Saves the analysis results to a JSON file."""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=4, ensure_ascii=False)
        print(f"Report saved to {filename}")
    except Exception as e:
        print(f"Error saving report: {e}")

def generate_readable_report(results):
    """Generates a readable text report."""
    report_lines = ["# TubeTruth Verification Report\n"]
    
    for item in results:
        timestamp = item.get('timestamp', 'N/A')
        claim = item.get('claim', 'N/A')
        judgment = item.get('judgment', {})
        status = judgment.get('status', 'UNKNOWN')
        
        icon = "❓"
        if status == "VERIFIED":
            icon = "✅"
        elif status == "HALLUCINATION":
            icon = "❌"
        elif status == "UNVERIFIABLE":
            icon = "⚠️"
            
        report_lines.append(f"## [{timestamp}] {icon} {status}")
        report_lines.append(f"**Claim:** {claim}")
        report_lines.append(f"**Reasoning:** {judgment.get('reasoning', 'N/A')}")
        
        if status == "HALLUCINATION":
            report_lines.append(f"**Correction:** {judgment.get('correction', 'N/A')}")
            
        if judgment.get('source'):
            report_lines.append(f"**Source:** {judgment.get('source')}")
            
        report_lines.append("---\n")
        
    return "\n".join(report_lines)
