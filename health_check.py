from flask import jsonify
import mysql.connector
from config import config

def register_health_routes(app, db_instance):
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """
        Basic health check endpoint
        Returns 200 if application is running
        """
        return jsonify({
            "status": "healthy",
            "service": "tenantguard",
            "version": "1.0.0"
        }), 200
    
    @app.route('/api/health/detailed', methods=['GET'])
    def detailed_health_check():
        """
        Detailed health check with database connectivity
        """
        health_status = {
            "status": "healthy",
            "checks": {}
        }
        
        # Check database connection
        try:
            conn = db_instance.connect()
            if conn and conn.is_connected():
                health_status["checks"]["database"] = {
                    "status": "healthy",
                    "message": "MySQL connection successful"
                }
                conn.close()
            else:
                health_status["checks"]["database"] = {
                    "status": "unhealthy",
                    "message": "MySQL connection failed"
                }
                health_status["status"] = "unhealthy"
        except Exception as e:
            health_status["checks"]["database"] = {
                "status": "unhealthy",
                "message": f"Database error: {str(e)}"
            }
            health_status["status"] = "unhealthy"
        
        # Check OpenAI API key
        if config.OPENAI_API_KEY and config.OPENAI_API_KEY.startswith('sk-'):
            health_status["checks"]["openai"] = {
                "status": "configured",
                "message": "API key present"
            }
        else:
            health_status["checks"]["openai"] = {
                "status": "warning",
                "message": "API key not configured"
            }
        
        # Check Pinecone configuration
        if config.PINECONE_API_KEY:
            health_status["checks"]["pinecone"] = {
                "status": "configured",
                "message": "API key present"
            }
        else:
            health_status["checks"]["pinecone"] = {
                "status": "warning",
                "message": "API key not configured"
            }
        
        status_code = 200 if health_status["status"] == "healthy" else 503
        return jsonify(health_status), status_code
    
    @app.route('/api/ready', methods=['GET'])
    def readiness_check():
        """
        Readiness probe for Kubernetes/container orchestration
        Checks if app is ready to serve traffic
        """
        try:
            # Check database
            conn = db_instance.connect()
            if not conn or not conn.is_connected():
                return jsonify({
                    "ready": False,
                    "reason": "Database not ready"
                }), 503
            conn.close()
            
            # Add other readiness checks here
            
            return jsonify({
                "ready": True,
                "message": "Application is ready"
            }), 200
            
        except Exception as e:
            return jsonify({
                "ready": False,
                "reason": str(e)
            }), 503
    
    @app.route('/api/live', methods=['GET'])
    def liveness_check():
        """
        Liveness probe for Kubernetes/container orchestration
        Simple check if app is alive
        """
        return jsonify({
            "alive": True
        }), 200