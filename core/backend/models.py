import uuid
from sqlalchemy.dialects.postgresql import UUID
from marshmallow import Schema, fields,ValidationError
from core import db
from datetime import datetime, timedelta, timezone



class ArtWorks(db.Model):
    __tablename__ = "artworks"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(255), unique=True, nullable=False)
    description = db.Column(db.String(255),nullable=False)
    price = db.Column(db.Float, nullable=False)
    # image = db.Column(db.String(255), nullable=True)
    images = db.relationship("ArtworkImage", back_populates="artwork", cascade="all, delete-orphan")
    showPrice = db.Column(db.Boolean, default=True)
    available = db.Column(db.Boolean, default=True)
    rating = db.Column(db.Float, default=0.0)
    rating_count = db.Column(db.Integer, default=0)
    
    def __init__(self,name,description,price,available,showPrice):
        self.name = name
        self.description= description
        self.price = price
        # self.images=image
        self.showPrice = showPrice
        self.available=available
       
    
    def to_dict(self):
     return {
        'id': self.id,
        'name': self.name,
        'description': self.description,
        'price': self.price,
        'showPrice': self.showPrice,
        'available': self.available,
        'rating': self.rating,
        'rating_count': self.rating_count,
        'images': [img.to_dict() for img in self.images]  # ← NEW
     }
        
    def __repr__(self):
        return f"<artworks {self.name}>"
    
class ArtworkImage(db.Model):
    __tablename__ = "artwork_images"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    artwork_id = db.Column(db.String(36), db.ForeignKey("artworks.id"), nullable=False)
    image_url = db.Column(db.String(255), nullable=False)

    artwork = db.relationship("ArtWorks", back_populates="images")

    def to_dict(self):
        return {
            "id": self.id,
            "image_url": self.image_url
        }
    

    
    
class Testimonials(db.Model):
    __tablename__ = "testimonials"
    
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(255), unique=True, nullable=False)
    review = db.Column(db.String(255),nullable=False)
    photo = db.Column(db.String(255), nullable=True)
    show = db.Column(db.Boolean, default=True)
    
    def __init__(self,name,review,photo):
        self.name = name
        self.review= review
        self.photo = photo
        self.show=True
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'review': self.review,
            'photo': self.photo,  
            'show':self.show,
        }
        
    def __repr__(self):
        return f"<testimonials {self.name}>" 
    
def must_be_str(value):
    if not isinstance(value, str):
        raise ValidationError("Must be a string.")
        
class ArtworksSchema(Schema):
    id = fields.UUID(dump_only=True)
    name = fields.String(required=True)
    description = fields.String(required=True)
    price = fields.Float(required=True)
    available = fields.Boolean(required=True)
    showPrice = fields.Boolean(required=True)
    image = fields.String(required=False, allow_none=True)
    
class TestimonialsSchema(Schema):
    name = fields.String(required=True,validate=must_be_str)
    review = fields.String(required=True,validate=must_be_str) 
    photo = fields.String(required=True) 
    
    

class RFQ(db.Model):
    __tablename__ = 'rfqs'

    id = db.Column(db.String(255), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(255), nullable=True)
    message = db.Column(db.Text, nullable=False)
    reviewed = db.Column(db.Boolean, default=False)
    artwork_id = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
     return {
        "id": self.id,
        "name": self.name,
        "email": self.email,
        "phone": self.phone,
        # "quantity": self.quantity,
        "message": self.message,
        "artwork_id": self.artwork_id,
        "reviewed": bool(self.reviewed),
        "created_at": self.created_at
    }
    
class RFQSchema(Schema):
    id = fields.String(dump_only=True)
    name = fields.String(required=True)
    email = fields.String(required=True)
    phone = fields.String(required=False)
    message = fields.String(required=True)
    artwork_id = fields.String(required=False)
    created_at = fields.DateTime(dump_only=True)
    reviewed = fields.Boolean()

rfq_schema = RFQSchema()
rfqs_schema = RFQSchema(many=True)


class YinshiSiteSettings(db.Model):
    __tablename__ = "yinshisitesettings"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    site_title = db.Column(db.String(255), default="Yinshi Wall Arts")
    site_description = db.Column(db.Text, default="Bring your walls to life with timeless art.")
    logo = db.Column(db.String(255), default="/src/assets/logo.png")
    contact_email = db.Column(db.String(255), default="info@yinshi.co.ke")
    address = db.Column(db.String(255), default="Nairobi, Kenya")
    whatsapp_number = db.Column(db.String(255), default="254700000000")
    instagram_link = db.Column(db.String(255), default="https://instagram.com/yinshiwallarts")
    facebook_link = db.Column(db.String(255), default="https://facebook.com/yinshiwallarts")
    whatsapp_link = db.Column(db.String(255), default="https://wa.me/254700000000")
    show_instagram = db.Column(db.Boolean, default=True)
    show_facebook = db.Column(db.Boolean, default=True)
    show_whatsapp = db.Column(db.Boolean, default=True)
    show_back_to_top = db.Column(db.Boolean, default=True)
    show_address = db.Column(db.Boolean, default=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
    

   
    
     