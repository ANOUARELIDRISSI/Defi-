from flask import Flask, render_template, request, jsonify, send_file
from orchestrator import DeFiOrchestrator
import os
import json
import io
from fpdf import FPDF
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
orchestrator = DeFiOrchestrator()

# Store last run result globally for simplicity in the MVP
last_result = None

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/run", methods=["POST"])
def run_agent():
    global last_result
    data = request.json
    goal = data.get("goal", "Maximize Yield")
    
    try:
        result = orchestrator.run(goal=goal)
        last_result = result # Save for download
        return jsonify({
            "status": "success",
            "data": result
        })
    except Exception as e:
        import traceback
        print(traceback.format_exc())
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route("/api/download/json")
def download_json():
    global last_result
    if not last_result:
        return jsonify({"status": "error", "message": "No strategy run yet"}), 400
    
    # Simple JSON export
    json_data = json.dumps(last_result, indent=4)
    return send_file(
        io.BytesIO(json_data.encode()),
        mimetype='application/json',
        as_attachment=True,
        download_name=f"wealthos_strategy_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
    )

@app.route("/api/download/pdf")
def download_pdf():
    global last_result
    if not last_result:
        return jsonify({"status": "error", "message": "No strategy run yet"}), 400
    
    # PDF generation using fpdf2
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 24)
        pdf.set_text_color(56, 189, 248) # WealthOS Sky Blue
        pdf.cell(0, 20, "WealthOS Executive Strategy", align="C")
        pdf.ln(20)
        
        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(100, 116, 139) # Slate
        pdf.cell(0, 10, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", align="C")
        pdf.ln(15)
        
        # Portfolio Summary
        pdf.set_font("Helvetica", "B", 16)
        pdf.set_text_color(30, 41, 59) # Slate-800
        pdf.set_fill_color(241, 245, 249) # Slate-100
        pdf.cell(0, 10, " 1. Portfolio Summary", fill=True)
        pdf.ln(12)
        
        pdf.set_font("Helvetica", "", 12)
        pdf.set_text_color(51, 65, 85) # Slate-700
        portfolio = last_result.get("current_portfolio", {})
        wallet = portfolio.get("wallet", {})
        summary_text = f"Address: {wallet.get('address')}\nETH Balance: {wallet.get('eth_balance')} ETH\nUSDC Balance: ${wallet.get('usdc_balance')}"
        pdf.multi_cell(0, 10, summary_text)
        pdf.ln(10)
        
        # Helper to clean text for non-unicode fonts
        def clean_text(text):
            return text.replace("→", "->").replace("–", "-").replace("—", "-").replace("#", "").replace("*", "").replace("`", "").encode('latin-1', 'replace').decode('latin-1')

        # Strategy Plan
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, " 2. Strategist Plan", fill=True)
        pdf.ln(12)
        
        pdf.set_font("Helvetica", "", 10)
        clean_plan = clean_text(last_result.get("strategy_plan", ""))
        pdf.multi_cell(0, 7, clean_plan)
        pdf.ln(10)
        
        # Risk Assessment
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, " 3. Risk Verification", fill=True)
        pdf.ln(12)
        
        pdf.set_font("Helvetica", "", 10)
        clean_risk = clean_text(last_result.get("risk_verification", ""))
        pdf.multi_cell(0, 7, clean_risk)
        pdf.ln(10)

        # ML Analysis Results
        ml_data = last_result.get("ml_analysis", {})
        if ml_data:
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(0, 10, " 4. Quantitative ML Analysis", fill=True)
            pdf.ln(12)
            
            ml_pred = ml_data.get("ml_prediction", {})
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 10, f"Ensemble Forecast: {ml_pred.get('predicted_price')} USD ({ml_pred.get('trend')})")
            pdf.ln(8)
            
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(0, 7, f"Consensus Strength: {ml_pred.get('consensus_strength')}")
            pdf.ln(7)
            
            penalized = ml_pred.get("penalized_models", [])
            if penalized:
                pdf.set_text_color(220, 38, 38) # Red
                pdf.cell(0, 7, f"Penalized Outliers: {', '.join(penalized)}")
                pdf.set_text_color(51, 65, 85) # Reset to Slate-700
                pdf.ln(7)
            
            pdf.ln(5)
            pdf.set_font("Helvetica", "I", 10)
            pdf.multi_cell(0, 7, "This forecast is generated using a 7-model ensemble (ARIMA, Holt-Winters, RF, XGBoost, SVR, Linear, KNN) with a 2.5% outlier penalty layer.")
            pdf.ln(10)
        
        # Final PDF binary
        pdf_bytes = pdf.output()
        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"wealthos_strategy_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
        )
    except Exception as pdf_err:
        import traceback
        print(f"PDF Error: {traceback.format_exc()}")
        return jsonify({"status": "error", "message": f"PDF Generation failed: {str(pdf_err)}"}), 500

@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "connected": orchestrator.blockchain.is_connected()})

if __name__ == "__main__":
    app.run(debug=False, port=5000)
