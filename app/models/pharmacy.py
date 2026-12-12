from datetime import datetime
from app.extensions import db


class Medicine(db.Model):
    __tablename__ = "medicines"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(80))
    manufacturer = db.Column(db.String(120))
    batch_number = db.Column(db.String(80))
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    stock_quantity = db.Column(db.Integer, nullable=False, default=0)
    expiry_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "category": self.category,
            "manufacturer": self.manufacturer, "batch_number": self.batch_number,
            "unit_price": float(self.unit_price), "stock_quantity": self.stock_quantity,
            "expiry_date": self.expiry_date.isoformat() if self.expiry_date else None,
        }
