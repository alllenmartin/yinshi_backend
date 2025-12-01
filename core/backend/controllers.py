from sqlalchemy.exc import DataError,IntegrityError
import uuid
from sqlalchemy.dialects.postgresql import UUID
from marshmallow import ValidationError
from datetime import datetime
import psycopg2
from flask import request, jsonify,current_app,abort
from .models import ArtWorks, Testimonials,ArtworksSchema,TestimonialsSchema,RFQ,rfq_schema,rfqs_schema,ArtworkImage,YinshiSiteSettings
from core import db
import os
from werkzeug.utils import secure_filename


artwork_schema = ArtworksSchema()
testimonials_schema= TestimonialsSchema()


def list_all_artworks_controller():
    artworks = ArtWorks.query.all()
    return jsonify([a.to_dict() for a in artworks])

def list_all_artworks_controllerTest():
    artworks = ArtworkImage.query.all()
    return jsonify([a.to_dict() for a in artworks])

def get_details_artworks_controller(artwork_id):
    artwork = ArtWorks.query.get(artwork_id)
    
    if not artwork:
        return jsonify({"error": "Artwork not found"}), 404

    return jsonify(artwork.to_dict())

def list_all_testimonials():
    testimonials = Testimonials.query.all()
    return jsonify([t.to_dict() for t in testimonials])




def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}

# def create_artworks_controller():
#     try:
#         # Get form data or JSON
#         if request.content_type.startswith('multipart/form-data'):
#             request_data = request.form.to_dict()
#         else:
#             request_data = request.get_json() or {}

#         # Image file or URL
#         image_file = request.files.get('image')
#         image_url = request_data.get('image')

#         image_path = None
#         if image_file and allowed_file(image_file.filename):
#             # Save file to absolute uploads folder
#             filename = secure_filename(image_file.filename)
#             full_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
#             image_file.save(full_path)
#             image_path = f"/uploads/{filename}"  # URL path for frontend
#         elif image_url:
#             image_path = image_url
#         else:
#             return jsonify({"error": "Either image file or image URL is required"}), 400

#         # Validate input
#         try:
#             data = artwork_schema.load(request_data)
#         except ValidationError as err:
#             return jsonify(err.messages), 400

#         # Add image path
#         data['image'] = image_path

#         # Save to DB
#         new_artwork = ArtWorks(**data)
#         db.session.add(new_artwork)
#         db.session.commit()

#     except IntegrityError as e:
#         db.session.rollback()
#         if isinstance(e.orig, psycopg2.errors.UniqueViolation):
#             return jsonify({"error": f"Artwork '{request_data.get('name')}' already exists."}), 400
#         return jsonify({"error": str(e)}), 500

#     except Exception as e:
#         db.session.rollback()
#         return jsonify({"error": str(e)}), 500

#     return jsonify({
#         "success": True,
#         "message": "Artwork created successfully!",
#         "data": artwork_schema.dump(new_artwork)
#     }), 201


# Create Artwork with multiple images
def create_artworks_controller():
    try:
        name = request.form.get("name")
        description = request.form.get("description")
        price = float(request.form.get("price") or 0)
        showPrice = request.form.get("showPrice") == "true"
        available = request.form.get("available") == "true"

        art = ArtWorks(
            name=name,
            description=description,
            price=price,
            showPrice=showPrice,
            available=available
        )
        db.session.add(art)
        db.session.commit()

        # Handle multiple image files
        files = request.files.getlist("images")
        for file in files:
            if file:
                filename = secure_filename(file.filename)
                filepath = os.path.join("uploads", filename)
                file.save(filepath)

                img = ArtworkImage(
                    artwork_id=art.id,
                    image_url=f"/uploads/{filename}"
                )
                db.session.add(img)

        # Handle single URL (if frontend sends imageUrl)
        image_urls = request.form.getlist("imageUrl")
        for url in image_urls:
            if url:
                img = ArtworkImage(artwork_id=art.id, image_url=url)
                db.session.add(img)

        db.session.commit()
        return jsonify(art.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


def create_testimonials():
    try:
        request_form = request.form.to_dict()  or request.get_json()
        try:
           data = testimonials_schema.load(request_form)
        except ValidationError as err:
             return jsonify(err.messages), 400
        
        if request_form['name'] == ''  or request_form['review'] == '':
            return jsonify({"error": "Missing required fields"}), 400

        new_testimony = Testimonials(**data)
        db.session.add(new_testimony)
        db.session.commit()
    
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


    return jsonify({
    "success": True,
    "message": "Review Added successfully!",
    "data": {
        "id": new_testimony.id,
        "name": new_testimony.name,
        "description": new_testimony.review
     }
      })
    
    
# def delete_artwork(artwork_id):
#     artwork = ArtWorks.query.get(artwork_id)
#     if not artwork:
#         abort(404, description="Artwork not found")

#     # Delete image file if it exists and is a local file
#     if artwork.image and not artwork.image.startswith("http"):
#         image_path = artwork.image.lstrip("/")  # remove leading slash if exists
#         if os.path.exists(image_path):
#             try:
#                 os.remove(image_path)
#             except Exception as e:
#                 print(f"Error deleting file {image_path}: {e}")

#     # Delete artwork from database
#     db.session.delete(artwork)
#     db.session.commit()

#     return jsonify({"message": "Artwork deleted successfully"}), 200

def delete_artwork(art_id):
    try:
        art = ArtWorks.query.get(art_id)
        if not art:
            return jsonify({"error": "Artwork not found"}), 404

        # Delete all image files + DB records
        images = ArtworkImage.query.filter_by(artwork_id=art_id).all()
        for img in images:
            # Remove file only if it is a local upload
            if img.image_url.startswith("/uploads/"):
                file_path = os.path.join("uploads", img.image_url.replace("/uploads/", ""))
                if os.path.exists(file_path):
                    os.remove(file_path)

            db.session.delete(img)

        # Delete artwork record
        db.session.delete(art)
        db.session.commit()

        return jsonify({"message": "Artwork and its images deleted successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500



# def update_artwork(artwork_id):
#     artwork = ArtWorks.query.get(artwork_id)
#     if not artwork:
#         abort(404, description="Artwork not found")

#     # Handle JSON or FormData
#     if request.content_type.startswith("application/json"):
#         data = request.json
#     else:
#         data = request.form

#     # Update fields
#     artwork.name = data.get("name", artwork.name)
#     artwork.description = data.get("description", artwork.description)
#     artwork.price = data.get("price", artwork.price)
#     artwork.showPrice = str(data.get("showPrice", artwork.showPrice)).lower() == "true"
#     artwork.available = str(data.get("available", artwork.available)).lower() == "true"

#     # Handle uploaded image
#     if "image" in request.files:
#         file = request.files["image"]
#         filename = secure_filename(file.filename)
#         file.save(os.path.join("uploads", filename))
#         artwork.image = f"/uploads/{filename}"
#     elif "image" in data and data["image"]:
#         artwork.image = data["image"]  # URL string

#     db.session.commit()

#     return jsonify({
#         "id": artwork.id,
#         "name": artwork.name,
#         "description": artwork.description,
#         "price": artwork.price,
#         "showPrice": artwork.showPrice,
#         "available": artwork.available,
#         "image": artwork.image
#     }), 200
    
    
def update_artwork(artwork_id):
    try:
        art = ArtWorks.query.get(artwork_id)
        if not art:
            return jsonify({"error": "Artwork not found"}), 404

        # === Update basic fields ===
        art.name = request.form.get("name", art.name)
        art.description = request.form.get("description", art.description)
        art.price = float(request.form.get("price") or art.price)
        art.showPrice = request.form.get("showPrice") == "true" if "showPrice" in request.form else art.showPrice
        art.available = request.form.get("available") == "true" if "available" in request.form else art.available

        # === OPTIONAL: CLEAR OLD IMAGES ===
        clear_images = request.form.get("clearImages")    # send "true" from frontend to clear
        if clear_images == "true":
            ArtworkImage.query.filter_by(artwork_id=art.id).delete()

        # === Handle NEW uploaded images ===
        new_files = request.files.getlist("images")
        for file in new_files:
            if file:
                filename = secure_filename(file.filename)
                filepath = os.path.join("uploads", filename)
                file.save(filepath)

                db.session.add(ArtworkImage(
                    artwork_id=art.id,
                    image_url=f"/uploads/{filename}"
                ))

        # === Handle NEW image URLs ===
        new_urls = request.form.getlist("imageUrl")
        for url in new_urls:
            if url:
                db.session.add(ArtworkImage(
                    artwork_id=art.id,
                    image_url=url
                ))

        db.session.commit()
        return jsonify(art.to_dict()), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
def rate_artwork(artwork_id):
    try:
        data = request.get_json()
        new_rating = data.get("rating")

        if new_rating is None or not (0 <= new_rating <= 5):
            return {"error": "Rating must be between 0 and 5"}, 400

        artwork = ArtWorks.query.get_or_404(artwork_id)

        # Initialize to 0 if None
        current_rating = artwork.rating if artwork.rating is not None else 0
        rating_count = artwork.rating_count if artwork.rating_count is not None else 0

        # Compute new average
        total_rating = current_rating * rating_count
        rating_count += 1
        artwork.rating = (total_rating + float(new_rating)) / rating_count
        artwork.rating_count = rating_count

        db.session.commit()

        return {"message": "Rating submitted", "rating": artwork.rating}, 200

    except Exception as e:
        print("Error rating artwork:", e)
        return {"error": "Internal server error"}, 500
    
    
def create_rfq(artwork_id):
    try:
        data = request.json
        print("RFQ incoming data:", data)

        rfq = RFQ(
            artwork_id=artwork_id,
            name=data.get("name"),
            email=data.get("email"),
            phone=data.get("phone"),
            message=data.get("message")
        )
        db.session.add(rfq)
        db.session.commit()

        return jsonify({"message": "RFQ submitted"}), 201

    except Exception as e:
        import traceback
        traceback.print_exc()  # 🔥 THIS PRINTS FULL ERROR
        
        return jsonify({"error": str(e)}), 500
    
def get_rfq(id):
    rfq = RFQ.query.get(id)
    if not rfq:
        return jsonify({"error": "RFQ not found"}), 404
    return jsonify(rfq_schema.dump(rfq)), 200

def get_all_rfqs():
    try:
        # Get all RFQs ordered by creation date descending
        rfqs = RFQ.query.order_by(RFQ.created_at.desc()).all()
        # Serialize with Marshmallow schema
        return jsonify(rfqs_schema.dump(rfqs)), 200
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500
    
    
def mark_rfq_reviewed(rfq_id):
    try:
        rfq = RFQ.query.get(rfq_id)
        if not rfq:
            return jsonify({"error": "RFQ not found"}), 404

        rfq.reviewed = True
        db.session.commit()

        return jsonify({
            "message": "RFQ marked as reviewed",
            "rfq": rfq.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    

def get_settings():
    settings = YinshiSiteSettings.query.first()

    if not settings:
        return jsonify({"error": "No settings found"}), 400

    return jsonify({
        "siteTitle": settings.site_title,
        "siteDescription": settings.site_description,
        "logo": settings.logo,

        "contactEmail": settings.contact_email,
        "address": settings.address,
        "whatsappNumber": settings.whatsapp_number,

        "socialLinks": {
            "instagram": settings.instagram_link,
            "facebook": settings.facebook_link,
            "whatsapp": settings.whatsapp_link,
        },

        "footer": {
            "showInstagram": settings.show_instagram,
            "showFacebook": settings.show_facebook,
            "showWhatsapp": settings.show_whatsapp,
            "showBackToTop": settings.show_back_to_top,
            "showAddress": settings.show_address,
        }
    })
    

def update_settings():
    data = request.json
    settings = YinshiSiteSettings.query.first()

    settings.site_title = data.get("siteTitle")
    settings.site_description = data.get("siteDescription")
    settings.logo = data.get("logo")
    settings.contact_email = data.get("contactEmail")
    settings.address = data.get("address")
    settings.whatsapp_number = data.get("whatsappNumber")

    settings.instagram = data["socialLinks"]["instagram"]
    settings.facebook = data["socialLinks"]["facebook"]
    settings.whatsapp_link = data["socialLinks"]["whatsapp"]

    settings.show_instagram = data["footer"]["showInstagram"]
    settings.show_facebook = data["footer"]["showFacebook"]
    settings.show_whatsapp = data["footer"]["showWhatsapp"]
    settings.show_back_to_top = data["footer"]["showBackToTop"]
    settings.show_address = data["footer"]["showAddress"]

    db.session.commit()
    return jsonify({"message": "Settings updated"})

    


    