"""
Load testing configuration for the Security Platform API.
"""
import json
import random
from locust import HttpUser, task, between, events
from typing import Dict, Any

class SecurityPlatformUser(HttpUser):
    """Simulates a user interacting with the Security Platform API."""
    
    wait_time = between(1, 3)  # Wait 1-3 seconds between requests
    token = None
    user_data = None
    
    def on_start(self):
        """Login when the user starts."""
        self.login()
    
    def login(self):
        """Login to get authentication token."""
        try:
            # Randomly choose between admin and user
            if random.choice([True, False]):
                credentials = {
                    "username": "admin",
                    "password": "admin123"
                }
            else:
                credentials = {
                    "username": "user", 
                    "password": "user123"
                }
            
            response = self.client.post("/api/auth/login", json=credentials)
            
            if response.status_code == 200:
                data = response.json()
                self.token = data.get("token")
                self.user_data = data.get("user")
                self.client.headers.update({
                    "Authorization": f"Bearer {self.token}"
                })
            else:
                print(f"Login failed: {response.status_code}")
                
        except Exception as e:
            print(f"Login error: {str(e)}")
    
    @task(3)
    def get_dashboard(self):
        """Get dashboard data."""
        if self.token:
            self.client.get("/api/dashboard")
    
    @task(2)
    def get_profile(self):
        """Get user profile."""
        if self.token:
            self.client.get("/api/auth/profile")
    
    @task(2)
    def predict_fraud(self):
        """Test fraud prediction."""
        if self.token:
            # Generate random fraud data
            fraud_data = self.generate_fraud_data()
            self.client.post("/api/predict/fraud", json=fraud_data)
    
    @task(2)
    def predict_intrusion(self):
        """Test intrusion detection."""
        if self.token:
            # Generate random intrusion data
            intrusion_data = self.generate_intrusion_data()
            self.client.post("/api/predict/intrusion", json=intrusion_data)
    
    @task(1)
    def get_blockchain_chain(self):
        """Get blockchain chain."""
        if self.token:
            self.client.get("/api/blockchain/chain")
    
    @task(1)
    def add_blockchain_block(self):
        """Add block to blockchain."""
        if self.token:
            block_data = {
                "log_data": f"Test block {random.randint(1000, 9999)}"
            }
            self.client.post("/api/blockchain/add", json=block_data)
    
    @task(1)
    def validate_blockchain(self):
        """Validate blockchain."""
        if self.token:
            self.client.get("/api/blockchain/validate")
    
    @task(1)
    def scan_vulnerability(self):
        """Scan for vulnerabilities (admin only)."""
        if self.token and self.user_data and self.user_data.get("role") == "admin":
            scan_data = {
                "url": f"http://example{random.randint(1, 10)}.com"
            }
            self.client.post("/api/scan/vulnerability", json=scan_data)
    
    @task(1)
    def get_system_metrics(self):
        """Get system metrics."""
        if self.token:
            self.client.get("/api/metrics/system")
    
    @task(1)
    def get_performance_metrics(self):
        """Get performance metrics."""
        if self.token:
            self.client.get("/api/metrics/performance")
    
    def generate_fraud_data(self) -> Dict[str, Any]:
        """Generate random fraud detection data."""
        data = {
            "scaled_amount": round(random.uniform(10.0, 10000.0), 2),
            "scaled_time": random.randint(1000000000, 9999999999)
        }
        
        # Add V1 to V28 features
        for i in range(1, 29):
            data[f"V{i}"] = round(random.uniform(-10.0, 10.0), 6)
        
        return data
    
    def generate_intrusion_data(self) -> Dict[str, Any]:
        """Generate random intrusion detection data."""
        protocols = ["tcp", "udp", "icmp"]
        services = ["http", "ftp", "ssh", "smtp", "dns"]
        flags = ["SF", "S0", "REJ", "RSTO", "RSTOS0", "RSTR", "S1", "S2", "S3", "OTH"]
        
        return {
            "duration": random.randint(0, 1000),
            "protocol_type": random.choice(protocols),
            "service": random.choice(services),
            "flag": random.choice(flags),
            "src_bytes": random.randint(0, 1000000),
            "dst_bytes": random.randint(0, 1000000),
            "land": random.choice([0, 1]),
            "wrong_fragment": random.randint(0, 10),
            "urgent": random.randint(0, 10),
            "hot": random.randint(0, 10),
            "num_failed_logins": random.randint(0, 5),
            "logged_in": random.choice([0, 1]),
            "num_compromised": random.randint(0, 10),
            "root_shell": random.choice([0, 1]),
            "su_attempted": random.choice([0, 1]),
            "num_root": random.randint(0, 10),
            "num_file_creations": random.randint(0, 10),
            "num_shells": random.randint(0, 10),
            "num_access_files": random.randint(0, 10),
            "num_outbound_cmds": random.randint(0, 10),
            "is_host_login": random.choice([0, 1]),
            "is_guest_login": random.choice([0, 1]),
            "count": random.randint(1, 100),
            "srv_count": random.randint(1, 100),
            "serror_rate": round(random.uniform(0.0, 1.0), 2),
            "srv_serror_rate": round(random.uniform(0.0, 1.0), 2),
            "rerror_rate": round(random.uniform(0.0, 1.0), 2),
            "srv_rerror_rate": round(random.uniform(0.0, 1.0), 2),
            "same_srv_rate": round(random.uniform(0.0, 1.0), 2),
            "diff_srv_rate": round(random.uniform(0.0, 1.0), 2),
            "srv_diff_host_rate": round(random.uniform(0.0, 1.0), 2),
            "dst_host_count": random.randint(1, 100),
            "dst_host_srv_count": random.randint(1, 100),
            "dst_host_same_srv_rate": round(random.uniform(0.0, 1.0), 2),
            "dst_host_diff_srv_rate": round(random.uniform(0.0, 1.0), 2),
            "dst_host_same_src_port_rate": round(random.uniform(0.0, 1.0), 2),
            "dst_host_srv_diff_host_rate": round(random.uniform(0.0, 1.0), 2),
            "dst_host_serror_rate": round(random.uniform(0.0, 1.0), 2),
            "dst_host_srv_serror_rate": round(random.uniform(0.0, 1.0), 2),
            "dst_host_rerror_rate": round(random.uniform(0.0, 1.0), 2),
            "dst_host_srv_rerror_rate": round(random.uniform(0.0, 1.0), 2)
        }

class AdminUser(SecurityPlatformUser):
    """Simulates an admin user with additional privileges."""
    
    def on_start(self):
        """Login as admin."""
        credentials = {
            "username": "admin",
            "password": "admin123"
        }
        
        response = self.client.post("/api/auth/login", json=credentials)
        
        if response.status_code == 200:
            data = response.json()
            self.token = data.get("token")
            self.user_data = data.get("user")
            self.client.headers.update({
                "Authorization": f"Bearer {self.token}"
            })
    
    @task(2)
    def scan_vulnerability_admin(self):
        """Admin-specific vulnerability scanning."""
        scan_data = {
            "url": f"http://admin-test{random.randint(1, 100)}.com"
        }
        self.client.post("/api/scan/vulnerability", json=scan_data)
    
    @task(1)
    def get_admin_metrics(self):
        """Get admin-specific metrics."""
        self.client.get("/api/metrics/admin")

# Event handlers for monitoring
@events.request.add_listener
def my_request_handler(request_type, name, response_time, response_length, response, context, exception, start_time, url, **kwargs):
    """Custom request handler for monitoring."""
    if exception:
        print(f"Request failed: {name} - {exception}")
    else:
        print(f"Request successful: {name} - {response_time}ms")

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when a test is starting."""
    print("Load test starting...")

@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Called when a test is ending."""
    print("Load test ending...") 