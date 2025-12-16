from flask import Flask, request, jsonify

app = Flask(__name__)

# Dummy balance for demonstration
ACCOUNT_BALANCE = 50000

@app.route('/transfer', methods=['POST'])
def fund_transfer():
    data = request.json

    account_no = data.get('account')
    amount = float(data.get('amount'))
    bank_type = data.get('bankType')
    ifsc = data.get('ifsc', '')

    if amount <= 0:
        return jsonify({"status": "error", "message": "Invalid amount"}), 400

    if amount > ACCOUNT_BALANCE:
        return jsonify({"status": "error", "message": "Insufficient balance"}), 400

    if bank_type == "different" and ifsc == "":
        return jsonify({"status": "error", "message": "IFSC required"}), 400

    return jsonify({
        "status": "success",
        "message": "Fund transfer successful",
        "bankType": bank_type
    })

@app.route('/cards', methods=['GET'])
def credit_cards():
    return jsonify({
        "cards": [
            "Visa Platinum",
            "MasterCard Gold"
        ]
    })

if __name__ == "__main__":
    app.run(debug=True)
