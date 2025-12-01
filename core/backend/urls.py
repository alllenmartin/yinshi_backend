from flask import request
from flask_cors import cross_origin

from app import app
from .controllers import list_all_artworks_controller,update_settings,list_all_artworks_controllerTest,get_settings,rate_artwork,mark_rfq_reviewed,get_details_artworks_controller,get_rfq,get_all_rfqs,create_rfq,create_artworks_controller,list_all_testimonials,create_testimonials,delete_artwork,update_artwork



@app.route("/test", methods=['GET', 'POST'])
@cross_origin()
def art_worksd():
    if request.method == 'GET': return list_all_artworks_controllerTest()
    # if request.method == 'POST': return create_artworks_controller()
    else: return 'Method is Not Allowed'

@app.route("/artworks", methods=['GET', 'POST'])
@cross_origin()
def art_works():
    if request.method == 'GET': return list_all_artworks_controller()
    if request.method == 'POST': return create_artworks_controller()
    else: return 'Method is Not Allowed'
    
@app.route("/artworksdetails/<artwork_id>", methods=['GET'])
@cross_origin()
def art_works_details(artwork_id):
    if request.method == 'GET':
        return get_details_artworks_controller(artwork_id)
    else:
        return 'Method Not Allowed'
    

@app.route("/testimonials", methods=['GET', 'POST'])
@cross_origin()
def testimonials():
    if request.method == 'GET': return list_all_testimonials()
    if request.method == 'POST': return create_testimonials()
    else: return 'Method is Not Allowed'
    

@app.route("/artworks/<string:artwork_id>", methods=["PUT","DELETE"])
@cross_origin()
def update_artworks(artwork_id):
    if request.method == 'DELETE': return delete_artwork(artwork_id)
    if request.method == 'PUT': return update_artwork(artwork_id)
    else: return 'Method is Not Allowed'
    
@app.route("/artworks/<artwork_id>/rate", methods=["POST"])
@cross_origin()
def rating_artwork(artwork_id):
    if request.method == 'POST': return rate_artwork(artwork_id)
    else: return 'Method is Not Allowed'
    
    
@app.route("/artworks/<artwork_id>/rfq", methods=["POST"])
@cross_origin()
def rfqs(artwork_id):
    if request.method == 'POST': return create_rfq(artwork_id)
    else: return 'Method is Not Allowed'
    
@app.route("/rfq/all", methods=["GET"])
@cross_origin()
def rfqs_get():
 if request.method == 'GET': return get_all_rfqs()
 else: return 'Method is Not Allowed'
    
@app.route("/rfq/<id>", methods=["GET"])
@cross_origin()
def rfqs_single(id):
    if request.method == 'GET': return get_rfq(id)
    else: return 'Method is Not Allowed'
    
  
@app.route("/review/<string:rfq_id>", methods=["PUT"])
@cross_origin()
def mark_as_view(rfq_id):
    if request.method == 'PUT': return mark_rfq_reviewed(rfq_id)
    else: return 'Method is Not Allowed' 
    
    
@app.route("/settings", methods=["GET"])
@cross_origin()
def fetch_settings():
    if request.method == 'GET': return get_settings()
    else: return 'Method is Not Allowed' 
    
    
@app.route("/settings", methods=["PUT"])
@cross_origin()
def modify_settings():
    if request.method == 'PUT': return update_settings()
    else: return 'Method is Not Allowed' 
    
    
    

    