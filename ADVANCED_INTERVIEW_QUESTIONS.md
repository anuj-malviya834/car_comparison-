# 🚀 100 Advanced Backend Interview Questions - Part 2

## 📋 Project Context
**Role:** Senior Backend Developer  
**Tech Stack:** Python Flask, Advanced System Design, Microservices, DevOps  
**Focus:** Advanced concepts, System Design, Production-Ready Solutions  

---

## 🔥 **SECTION 1: ADVANCED FLASK & PYTHON (Questions 101-120)**

### **21. Advanced Flask Concepts**

**Q101:** How would you implement custom Flask middleware for request processing?
**A:**
```python
class RequestLoggingMiddleware:
    def __init__(self, app):
        self.app = app
        self.wsgi_app = app.wsgi_app
        app.wsgi_app = self
    
    def __call__(self, environ, start_response):
        def new_start_response(status, response_headers):
            # Log response details
            self.log_response(environ, status, response_headers)
            return start_response(status, response_headers)
        
        # Log request details
        self.log_request(environ)
        return self.wsgi_app(environ, new_start_response)
    
    def log_request(self, environ):
        logger.info(f"Request: {environ['REQUEST_METHOD']} {environ['PATH_INFO']}")
    
    def log_response(self, environ, status, headers):
        logger.info(f"Response: {status} for {environ['PATH_INFO']}")

# Usage
app = Flask(__name__)
RequestLoggingMiddleware(app)
```

**Q102:** How do you implement custom Flask CLI commands for your application?
**A:**
```python
import click
from flask.cli import with_appcontext

@click.command()
@click.option('--count', default=10, help='Number of sample records to create')
@with_appcontext
def init_sample_data(count):
    """Initialize database with sample data."""
    from src.database import db, College, User
    
    # Create sample users
    for i in range(count):
        user = User(
            name=f'User {i}',
            email=f'user{i}@example.com',
            role='student'
        )
        user.set_password('password123')
        db.session.add(user)
    
    # Create sample colleges
    for i in range(count):
        college = College(
            name=f'College {i}',
            location_city=f'City {i}',
            location_state=f'State {i}',
            college_type='private'
        )
        db.session.add(college)
    
    db.session.commit()
    click.echo(f'Created {count} sample users and colleges')

# Register command
app.cli.add_command(init_sample_data)

# Usage: flask init-sample-data --count 50
```

**Q103:** How do you implement Flask application factories with different configurations?
**A:**
```python
def create_app(config_name='development'):
    app = Flask(__name__)
    
    # Load configuration
    config_mapping = {
        'development': DevelopmentConfig,
        'testing': TestingConfig,
        'production': ProductionConfig
    }
    
    app.config.from_object(config_mapping[config_name])
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    
    # Register blueprints
    from .routes import register_blueprints
    register_blueprints(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register CLI commands
    register_cli_commands(app)
    
    return app

def register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Resource not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500

def register_cli_commands(app):
    @app.cli.command()
    def deploy():
        """Run deployment tasks."""
        # Upgrade database
        from flask_migrate import upgrade
        upgrade()
        
        # Create default admin user
        create_admin_user()
```

**Q104:** How do you implement request context and application context in Flask?
**A:**
```python
from flask import g, current_app, request

# Application context usage
def get_database_connection():
    if not hasattr(g, 'db_connection'):
        g.db_connection = current_app.config['DATABASE'].connect()
    return g.db_connection

@app.teardown_appcontext
def close_db_connection(exception):
    db_connection = getattr(g, 'db_connection', None)
    if db_connection is not None:
        db_connection.close()

# Request context usage
@app.before_request
def load_user():
    token = request.headers.get('Authorization')
    if token:
        try:
            payload = jwt.decode(token.split(' ')[1], current_app.config['SECRET_KEY'])
            g.current_user = User.query.get(payload['user_id'])
        except:
            g.current_user = None
    else:
        g.current_user = None

# Using outside request context
def send_async_email(app, msg):
    with app.app_context():
        mail.send(msg)

# Background task
def send_email_async(subject, recipients, body):
    msg = Message(subject, recipients=recipients, body=body)
    Thread(target=send_async_email, args=(current_app._get_current_object(), msg)).start()
```

**Q105:** How do you implement custom JSON serialization for complex objects?
**A:**
```python
from flask.json import JSONEncoder
from datetime import datetime
from decimal import Decimal

class CustomJSONEncoder(JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, Decimal):
            return float(obj)
        elif hasattr(obj, 'to_dict'):
            return obj.to_dict()
        elif hasattr(obj, '__dict__'):
            return {key: value for key, value in obj.__dict__.items() 
                   if not key.startswith('_')}
        return super().default(obj)

app.json_encoder = CustomJSONEncoder

# Advanced serialization with relationships
class College(db.Model):
    def to_dict(self, include_relationships=False):
        data = {
            'id': self.id,
            'name': self.name,
            'location_city': self.location_city,
            'created_at': self.created_at
        }
        
        if include_relationships:
            data['courses'] = [course.to_dict() for course in self.courses]
            data['reviews'] = [review.to_dict() for review in self.reviews[:5]]  # Limit reviews
        
        return data

# Usage in routes
@colleges_bp.route('/<int:college_id>')
def get_college(college_id):
    college = College.query.get_or_404(college_id)
    include_relations = request.args.get('include_relations', 'false').lower() == 'true'
    return jsonify(college.to_dict(include_relationships=include_relations))
```

### **22. Advanced Python Concepts**

**Q106:** How do you implement decorators for caching expensive operations?
**A:**
```python
import functools
import time
from threading import Lock

class TTLCache:
    def __init__(self, maxsize=128, ttl=300):
        self.cache = {}
        self.maxsize = maxsize
        self.ttl = ttl
        self.lock = Lock()
    
    def get(self, key):
        with self.lock:
            if key in self.cache:
                value, timestamp = self.cache[key]
                if time.time() - timestamp < self.ttl:
                    return value
                else:
                    del self.cache[key]
            return None
    
    def set(self, key, value):
        with self.lock:
            if len(self.cache) >= self.maxsize:
                # Remove oldest entry
                oldest_key = min(self.cache.keys(), 
                               key=lambda k: self.cache[k][1])
                del self.cache[oldest_key]
            
            self.cache[key] = (value, time.time())

def cached_with_ttl(ttl=300, maxsize=128):
    cache = TTLCache(maxsize=maxsize, ttl=ttl)
    
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Create cache key from function arguments
            key = str(args) + str(sorted(kwargs.items()))
            
            # Try to get from cache
            result = cache.get(key)
            if result is not None:
                return result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(key, result)
            return result
        
        wrapper.cache_info = lambda: {
            'cache_size': len(cache.cache),
            'max_size': cache.maxsize,
            'ttl': cache.ttl
        }
        wrapper.cache_clear = lambda: cache.cache.clear()
        
        return wrapper
    return decorator

# Usage
@cached_with_ttl(ttl=600, maxsize=100)
def get_college_statistics(college_id):
    # Expensive database operation
    college = College.query.get(college_id)
    stats = {
        'total_reviews': len(college.reviews),
        'average_rating': sum(r.overall_rating for r in college.reviews) / len(college.reviews),
        'course_count': len(college.courses)
    }
    return stats
```

**Q107:** How do you implement context managers for database transactions?
**A:**
```python
from contextlib import contextmanager
import logging

@contextmanager
def database_transaction():
    """Context manager for database transactions with automatic rollback on error."""
    try:
        db.session.begin()
        yield db.session
        db.session.commit()
        logging.info("Database transaction committed successfully")
    except Exception as e:
        db.session.rollback()
        logging.error(f"Database transaction rolled back due to error: {str(e)}")
        raise
    finally:
        db.session.close()

# Usage
def create_college_with_courses(college_data, courses_data):
    with database_transaction() as session:
        # Create college
        college = College(**college_data)
        session.add(college)
        session.flush()  # Get college ID without committing
        
        # Create courses
        for course_data in courses_data:
            course_data['college_id'] = college.id
            course = Course(**course_data)
            session.add(course)
        
        # If any error occurs, everything will be rolled back
        return college

# Advanced transaction manager with savepoints
@contextmanager
def nested_transaction():
    """Context manager for nested transactions using savepoints."""
    savepoint = db.session.begin_nested()
    try:
        yield db.session
        savepoint.commit()
    except Exception:
        savepoint.rollback()
        raise

def update_college_with_audit(college_id, update_data):
    with database_transaction():
        college = College.query.get(college_id)
        old_data = college.to_dict()
        
        # Update college in nested transaction
        with nested_transaction():
            for key, value in update_data.items():
                setattr(college, key, value)
        
        # Create audit log
        audit_log = AuditLog(
            action='UPDATE_COLLEGE',
            resource_id=college_id,
            old_values=old_data,
            new_values=college.to_dict()
        )
        db.session.add(audit_log)
```

**Q108:** How do you implement async operations in Flask?
**A:**
```python
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor
from flask import current_app

# Async database operations
async def async_database_operation():
    loop = asyncio.get_event_loop()
    
    def sync_db_operation():
        with current_app.app_context():
            return College.query.all()
    
    # Run sync operation in thread pool
    with ThreadPoolExecutor() as executor:
        result = await loop.run_in_executor(executor, sync_db_operation)
    
    return result

# Async HTTP requests
async def fetch_external_data(urls):
    async with aiohttp.ClientSession() as session:
        tasks = []
        for url in urls:
            task = asyncio.create_task(fetch_url(session, url))
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results

async def fetch_url(session, url):
    try:
        async with session.get(url, timeout=10) as response:
            return await response.json()
    except Exception as e:
        return {'error': str(e)}

# Flask route with async operations
@colleges_bp.route('/external-data')
def get_external_college_data():
    urls = [
        'https://api.university1.com/data',
        'https://api.university2.com/data',
        'https://api.university3.com/data'
    ]
    
    # Run async operations
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        results = loop.run_until_complete(fetch_external_data(urls))
        return jsonify({'data': results})
    finally:
        loop.close()

# Background task processing
from celery import Celery

celery = Celery('college_app')

@celery.task
def process_college_data_async(college_id):
    """Background task for processing college data."""
    with current_app.app_context():
        college = College.query.get(college_id)
        
        # Perform expensive operations
        calculate_rankings(college)
        update_statistics(college)
        send_notifications(college)
        
        return f"Processed data for {college.name}"

# Trigger background task
@colleges_bp.route('/<int:college_id>/process', methods=['POST'])
@admin_required
def trigger_college_processing(college_id):
    task = process_college_data_async.delay(college_id)
    return jsonify({
        'task_id': task.id,
        'status': 'processing',
        'message': 'College data processing started'
    })
```

**Q109:** How do you implement metaclasses for automatic model registration?
**A:**
```python
class ModelRegistryMeta(type):
    """Metaclass that automatically registers models."""
    registry = {}
    
    def __new__(cls, name, bases, attrs):
        new_class = super().__new__(cls, name, bases, attrs)
        
        # Register model if it has a __tablename__
        if hasattr(new_class, '__tablename__'):
            cls.registry[name] = new_class
            
            # Add automatic timestamp fields
            if not hasattr(new_class, 'created_at'):
                new_class.created_at = db.Column(db.DateTime, default=datetime.utcnow)
            if not hasattr(new_class, 'updated_at'):
                new_class.updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
            
            # Add automatic to_dict method if not present
            if not hasattr(new_class, 'to_dict'):
                new_class.to_dict = cls._generate_to_dict(new_class)
        
        return new_class
    
    @staticmethod
    def _generate_to_dict(model_class):
        def to_dict(self):
            result = {}
            for column in model_class.__table__.columns:
                value = getattr(self, column.name)
                if isinstance(value, datetime):
                    value = value.isoformat()
                result[column.name] = value
            return result
        return to_dict

class BaseModel(db.Model, metaclass=ModelRegistryMeta):
    __abstract__ = True
    
    id = db.Column(db.Integer, primary_key=True)

# Usage
class College(BaseModel):
    __tablename__ = 'colleges'
    name = db.Column(db.String(200), nullable=False)
    location_city = db.Column(db.String(100), nullable=False)

class Course(BaseModel):
    __tablename__ = 'courses'
    name = db.Column(db.String(200), nullable=False)
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'))

# Access registered models
def get_all_models():
    return ModelRegistryMeta.registry

def create_all_tables():
    for model_name, model_class in ModelRegistryMeta.registry.items():
        print(f"Creating table for {model_name}")
    db.create_all()
```

**Q110:** How do you implement custom property descriptors for model validation?
**A:**
```python
class ValidatedProperty:
    def __init__(self, validator_func, error_message="Invalid value"):
        self.validator_func = validator_func
        self.error_message = error_message
        self.name = None
    
    def __set_name__(self, owner, name):
        self.name = f'_{name}'
    
    def __get__(self, instance, owner):
        if instance is None:
            return self
        return getattr(instance, self.name, None)
    
    def __set__(self, instance, value):
        if not self.validator_func(value):
            raise ValueError(f"{self.error_message}: {value}")
        setattr(instance, self.name, value)

# Validators
def validate_email(email):
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_rating(rating):
    return isinstance(rating, (int, float)) and 1 <= rating <= 5

def validate_positive_integer(value):
    return isinstance(value, int) and value > 0

# Model with validated properties
class User(BaseModel):
    __tablename__ = 'users'
    
    name = db.Column(db.String(100), nullable=False)
    _email = db.Column('email', db.String(120), unique=True, nullable=False)
    
    # Validated properties
    email = ValidatedProperty(validate_email, "Invalid email format")
    
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

class Review(BaseModel):
    __tablename__ = 'reviews'
    
    _overall_rating = db.Column('overall_rating', db.Float, nullable=False)
    _teaching_quality = db.Column('teaching_quality', db.Float)
    
    # Validated properties
    overall_rating = ValidatedProperty(validate_rating, "Rating must be between 1 and 5")
    teaching_quality = ValidatedProperty(validate_rating, "Rating must be between 1 and 5")

# Usage
try:
    user = User(name="John Doe", email="invalid-email")  # Raises ValueError
except ValueError as e:
    print(f"Validation error: {e}")

try:
    review = Review(overall_rating=6)  # Raises ValueError
except ValueError as e:
    print(f"Validation error: {e}")
```

---

## 🔥 **SECTION 2: MICROSERVICES & DISTRIBUTED SYSTEMS (Questions 121-140)**

### **23. Microservices Architecture**

**Q111:** How would you decompose your monolithic college application into microservices?
**A:**
```python
# Service decomposition strategy:

# 1. User Service
class UserService:
    """Handles authentication, user management, and profiles."""
    
    def __init__(self):
        self.db = UserDatabase()
        self.jwt_manager = JWTManager()
        self.event_publisher = EventPublisher()
    
    def create_user(self, user_data):
        user = self.db.create_user(user_data)
        
        # Publish user created event
        self.event_publisher.publish('user.created', {
            'user_id': user.id,
            'email': user.email,
            'role': user.role
        })
        
        return user
    
    def authenticate(self, email, password):
        user = self.db.get_user_by_email(email)
        if user and user.check_password(password):
            token = self.jwt_manager.create_token(user)
            
            # Publish login event
            self.event_publisher.publish('user.logged_in', {
                'user_id': user.id,
                'timestamp': datetime.utcnow()
            })
            
            return token
        return None

# 2. College Service
class CollegeService:
    """Manages college data, courses, and search functionality."""
    
    def __init__(self):
        self.db = CollegeDatabase()
        self.search_engine = ElasticsearchClient()
        self.cache = RedisCache()
    
    def get_college(self, college_id):
        # Try cache first
        cached_college = self.cache.get(f"college:{college_id}")
        if cached_college:
            return cached_college
        
        college = self.db.get_college(college_id)
        if college:
            self.cache.set(f"college:{college_id}", college, ttl=3600)
        
        return college
    
    def search_colleges(self, query, filters):
        return self.search_engine.search(query, filters)

# 3. Review Service
class ReviewService:
    """Handles reviews, ratings, and moderation."""
    
    def __init__(self):
        self.db = ReviewDatabase()
        self.notification_service = NotificationServiceClient()
        self.college_service = CollegeServiceClient()
    
    def create_review(self, user_id, college_id, review_data):
        # Verify college exists
        college = self.college_service.get_college(college_id)
        if not college:
            raise ValueError("College not found")
        
        review = self.db.create_review(user_id, college_id, review_data)
        
        # Notify admins for moderation
        self.notification_service.notify_admin_new_review(review)
        
        return review

# 4. Notification Service
class NotificationService:
    """Handles all notifications - email, SMS, push notifications."""
    
    def __init__(self):
        self.email_client = EmailClient()
        self.sms_client = SMSClient()
        self.push_client = PushNotificationClient()
    
    def send_notification(self, user_id, message, channels=['email']):
        user = self.get_user_preferences(user_id)
        
        for channel in channels:
            if channel in user.notification_preferences:
                if channel == 'email':
                    self.email_client.send(user.email, message)
                elif channel == 'sms':
                    self.sms_client.send(user.phone, message)
                elif channel == 'push':
                    self.push_client.send(user.device_tokens, message)

# 5. API Gateway
class APIGateway:
    """Routes requests to appropriate microservices."""
    
    def __init__(self):
        self.user_service = UserServiceClient()
        self.college_service = CollegeServiceClient()
        self.review_service = ReviewServiceClient()
        self.rate_limiter = RateLimiter()
    
    @app.route('/api/colleges/<int:college_id>/reviews', methods=['POST'])
    def create_review(college_id):
        # Rate limiting
        if not self.rate_limiter.allow_request(request.remote_addr):
            return jsonify({'error': 'Rate limit exceeded'}), 429
        
        # Authentication
        user = self.user_service.validate_token(
            request.headers.get('Authorization')
        )
        if not user:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Create review
        review = self.review_service.create_review(
            user.id, college_id, request.json
        )
        
        return jsonify(review.to_dict()), 201
```

**Q112:** How do you handle inter-service communication?
**A:**
```python
# 1. Synchronous Communication (HTTP/REST)
class ServiceClient:
    def __init__(self, service_url, timeout=30):
        self.service_url = service_url
        self.timeout = timeout
        self.session = requests.Session()
        
        # Add retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
    
    def make_request(self, method, endpoint, **kwargs):
        url = f"{self.service_url}{endpoint}"
        
        try:
            response = self.session.request(
                method, url, timeout=self.timeout, **kwargs
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            raise ServiceTimeoutError(f"Timeout calling {url}")
        except requests.exceptions.RequestException as e:
            raise ServiceCommunicationError(f"Error calling {url}: {str(e)}")

# 2. Asynchronous Communication (Message Queues)
import pika
import json

class MessagePublisher:
    def __init__(self, rabbitmq_url):
        self.connection = pika.BlockingConnection(
            pika.URLParameters(rabbitmq_url)
        )
        self.channel = self.connection.channel()
    
    def publish_event(self, exchange, routing_key, message):
        self.channel.basic_publish(
            exchange=exchange,
            routing_key=routing_key,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2,  # Make message persistent
                timestamp=int(time.time())
            )
        )

class MessageConsumer:
    def __init__(self, rabbitmq_url):
        self.connection = pika.BlockingConnection(
            pika.URLParameters(rabbitmq_url)
        )
        self.channel = self.connection.channel()
    
    def consume_events(self, queue_name, callback):
        self.channel.basic_consume(
            queue=queue_name,
            on_message_callback=callback,
            auto_ack=False
        )
        self.channel.start_consuming()

# Event handlers
def handle_user_created(ch, method, properties, body):
    try:
        event_data = json.loads(body)
        user_id = event_data['user_id']
        
        # Create user profile in college service
        create_user_profile(user_id)
        
        # Send welcome email
        send_welcome_email(event_data['email'])
        
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        logger.error(f"Error handling user created event: {str(e)}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

# 3. Service Discovery
class ServiceRegistry:
    def __init__(self, consul_client):
        self.consul = consul_client
    
    def register_service(self, service_name, service_id, address, port):
        self.consul.agent.service.register(
            name=service_name,
            service_id=service_id,
            address=address,
            port=port,
            check=consul.Check.http(f"http://{address}:{port}/health", 
                                  interval="10s")
        )
    
    def discover_service(self, service_name):
        services = self.consul.health.service(service_name, passing=True)[1]
        if services:
            service = random.choice(services)
            return f"http://{service['Service']['Address']}:{service['Service']['Port']}"
        raise ServiceNotFoundError(f"Service {service_name} not found")

# Circuit breaker pattern
class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60, expected_exception=Exception):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.expected_exception = expected_exception
        self.failure_count = 0
        self.last_failure_time = None
        self.state = 'CLOSED'  # CLOSED, OPEN, HALF_OPEN
    
    def __call__(self, func):
        def wrapper(*args, **kwargs):
            if self.state == 'OPEN':
                if time.time() - self.last_failure_time > self.timeout:
                    self.state = 'HALF_OPEN'
                else:
                    raise CircuitBreakerOpenError("Circuit breaker is OPEN")
            
            try:
                result = func(*args, **kwargs)
                self.on_success()
                return result
            except self.expected_exception as e:
                self.on_failure()
                raise e
        
        return wrapper
    
    def on_success(self):
        self.failure_count = 0
        self.state = 'CLOSED'
    
    def on_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = 'OPEN'

# Usage
@CircuitBreaker(failure_threshold=3, timeout=30)
def call_external_service():
    response = requests.get('http://external-service/api/data')
    return response.json()
```

**Q113:** How do you implement distributed transactions across microservices?
**A:**
```python
# Saga Pattern Implementation
class SagaOrchestrator:
    def __init__(self):
        self.steps = []
        self.compensations = []
    
    def add_step(self, action, compensation):
        self.steps.append(action)
        self.compensations.append(compensation)
    
    def execute(self):
        executed_steps = []
        
        try:
            for i, step in enumerate(self.steps):
                result = step()
                executed_steps.append(i)
                
            return True
        except Exception as e:
            # Compensate in reverse order
            for step_index in reversed(executed_steps):
                try:
                    self.compensations[step_index]()
                except Exception as comp_error:
                    logger.error(f"Compensation failed: {comp_error}")
            
            raise e

# Example: User registration saga
def register_user_saga(user_data):
    saga = SagaOrchestrator()
    
    # Step 1: Create user in user service
    def create_user():
        return user_service.create_user(user_data)
    
    def delete_user():
        user_service.delete_user(user_data['email'])
    
    saga.add_step(create_user, delete_user)
    
    # Step 2: Create profile in profile service
    def create_profile():
        return profile_service.create_profile(user_data)
    
    def delete_profile():
        profile_service.delete_profile(user_data['email'])
    
    saga.add_step(create_profile, delete_profile)
    
    # Step 3: Send welcome email
    def send_welcome_email():
        return notification_service.send_welcome_email(user_data['email'])
    
    def send_cancellation_email():
        notification_service.send_cancellation_email(user_data['email'])
    
    saga.add_step(send_welcome_email, send_cancellation_email)
    
    return saga.execute()

# Event Sourcing for distributed transactions
class EventStore:
    def __init__(self):
        self.events = []
    
    def append_event(self, event):
        event['timestamp'] = datetime.utcnow()
        event['version'] = len(self.events) + 1
        self.events.append(event)
    
    def get_events(self, aggregate_id=None):
        if aggregate_id:
            return [e for e in self.events if e.get('aggregate_id') == aggregate_id]
        return self.events

class UserAggregate:
    def __init__(self, user_id):
        self.user_id = user_id
        self.events = []
        self.state = {}
    
    def create_user(self, user_data):
        event = {
            'event_type': 'UserCreated',
            'aggregate_id': self.user_id,
            'data': user_data
        }
        self.apply_event(event)
        self.events.append(event)
    
    def apply_event(self, event):
        if event['event_type'] == 'UserCreated':
            self.state.update(event['data'])
        elif event['event_type'] == 'UserUpdated':
            self.state.update(event['data'])
    
    def get_uncommitted_events(self):
        return self.events

# Two-Phase Commit (2PC) - Use sparingly
class TwoPhaseCommitCoordinator:
    def __init__(self, participants):
        self.participants = participants
        self.transaction_id = str(uuid.uuid4())
    
    def execute_transaction(self, operations):
        # Phase 1: Prepare
        prepared_participants = []
        
        try:
            for participant, operation in zip(self.participants, operations):
                if participant.prepare(self.transaction_id, operation):
                    prepared_participants.append(participant)
                else:
                    raise TransactionAbortError("Participant failed to prepare")
            
            # Phase 2: Commit
            for participant in prepared_participants:
                participant.commit(self.transaction_id)
            
            return True
            
        except Exception as e:
            # Abort transaction
            for participant in prepared_participants:
                participant.abort(self.transaction_id)
            raise e

class DatabaseParticipant:
    def __init__(self, db_connection):
        self.db = db_connection
        self.prepared_transactions = {}
    
    def prepare(self, transaction_id, operation):
        try:
            # Start transaction but don't commit
            self.db.begin()
            operation(self.db)
            
            # Store transaction state
            self.prepared_transactions[transaction_id] = self.db.get_transaction()
            return True
        except Exception:
            self.db.rollback()
            return False
    
    def commit(self, transaction_id):
        if transaction_id in self.prepared_transactions:
            self.db.commit()
            del self.prepared_transactions[transaction_id]
    
    def abort(self, transaction_id):
        if transaction_id in self.prepared_transactions:
            self.db.rollback()
            del self.prepared_transactions[transaction_id]
```

**Q114:** How do you implement service mesh for microservices?
**A:**
```python
# Service mesh configuration with Istio
# istio-config.yaml
apiVersion: networking.istio.io/v1alpha3
kind: VirtualService
metadata:
  name: college-service
spec:
  http:
  - match:
    - headers:
        canary:
          exact: "true"
    route:
    - destination:
        host: college-service
        subset: v2
      weight: 100
  - route:
    - destination:
        host: college-service
        subset: v1
      weight: 90
    - destination:
        host: college-service
        subset: v2
      weight: 10

# Python service mesh integration
class ServiceMeshClient:
    def __init__(self, service_name):
        self.service_name = service_name
        self.tracer = opentracing.tracer
    
    def make_request(self, endpoint, method='GET', **kwargs):
        # Create span for distributed tracing
        with self.tracer.start_span(f"{self.service_name}.{endpoint}") as span:
            span.set_tag('service.name', self.service_name)
            span.set_tag('http.method', method)
            
            # Inject trace context into headers
            headers = kwargs.get('headers', {})
            self.tracer.inject(span.context, opentracing.Format.HTTP_HEADERS, headers)
            kwargs['headers'] = headers
            
            try:
                response = requests.request(method, endpoint, **kwargs)
                span.set_tag('http.status_code', response.status_code)
                
                if response.status_code >= 400:
                    span.set_tag('error', True)
                    span.log_kv({'error.message': response.text})
                
                return response
            except Exception as e:
                span.set_tag('error', True)
                span.log_kv({'error.message': str(e)})
                raise

# Circuit breaker with service mesh
class ServiceMeshCircuitBreaker:
    def __init__(self, service_name, failure_threshold=5):
        self.service_name = service_name
        self.failure_threshold = failure_threshold
        self.failure_count = 0
        self.last_failure_time = None
        self.state = 'CLOSED'
    
    def call_service(self, endpoint, **kwargs):
        if self.state == 'OPEN':
            if time.time() - self.last_failure_time > 60:  # 60 second timeout
                self.state = 'HALF_OPEN'
            else:
                raise CircuitBreakerOpenError(f"Circuit breaker open for {self.service_name}")
        
        try:
            client = ServiceMeshClient(self.service_name)
            response = client.make_request(endpoint, **kwargs)
            
            if response.status_code < 500:
                self.on_success()
            else:
                self.on_failure()
            
            return response
        except Exception as e:
            self.on_failure()
            raise e
    
    def on_success(self):
        self.failure_count = 0
        self.state = 'CLOSED'
    
    def on_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = 'OPEN'

# Load balancing with service mesh
class ServiceMeshLoadBalancer:
    def __init__(self, service_name):
        self.service_name = service_name
        self.service_registry = ServiceRegistry()
    
    def get_service_instance(self, load_balancing_strategy='round_robin'):
        instances = self.service_registry.get_healthy_instances(self.service_name)
        
        if not instances:
            raise NoHealthyInstancesError(f"No healthy instances for {self.service_name}")
        
        if load_balancing_strategy == 'round_robin':
            return self.round_robin_select(instances)
        elif load_balancing_strategy == 'least_connections':
            return self.least_connections_select(instances)
        elif load_balancing_strategy == 'weighted':
            return self.weighted_select(instances)
        
        return random.choice(instances)
    
    def round_robin_select(self, instances):
        # Implementation of round-robin selection
        if not hasattr(self, '_round_robin_index'):
            self._round_robin_index = 0
        
        instance = instances[self._round_robin_index % len(instances)]
        self._round_robin_index += 1
        return instance
```

**Q115:** How do you handle data consistency in microservices?
**A:**
```python
# Eventually Consistent Data with Event Sourcing
class EventSourcingRepository:
    def __init__(self, event_store):
        self.event_store = event_store
    
    def save_aggregate(self, aggregate):
        events = aggregate.get_uncommitted_events()
        for event in events:
            self.event_store.append_event(event)
        aggregate.mark_events_as_committed()
    
    def load_aggregate(self, aggregate_id, aggregate_class):
        events = self.event_store.get_events(aggregate_id)
        aggregate = aggregate_class(aggregate_id)
        
        for event in events:
            aggregate.apply_event(event)
        
        return aggregate

# CQRS (Command Query Responsibility Segregation)
class CommandHandler:
    def __init__(self, repository):
        self.repository = repository
    
    def handle_create_college(self, command):
        college = CollegeAggregate(command.college_id)
        college.create(command.college_data)
        self.repository.save_aggregate(college)
        
        # Publish event for read model update
        event_publisher.publish('college.created', {
            'college_id': command.college_id,
            'data': command.college_data
        })

class QueryHandler:
    def __init__(self, read_model_db):
        self.read_db = read_model_db
    
    def get_college(self, college_id):
        return self.read_db.get_college(college_id)
    
    def search_colleges(self, criteria):
        return self.read_db.search_colleges(criteria)

# Read model updater (event handler)
class ReadModelUpdater:
    def __init__(self, read_db):
        self.read_db = read_db
    
    def handle_college_created(self, event):
        college_data = event['data']
        college_data['id'] = event['college_id']
        self.read_db.insert_college(college_data)
    
    def handle_college_updated(self, event):
        self.read_db.update_college(event['college_id'], event['data'])

# Distributed Cache for consistency
class DistributedCache:
    def __init__(self, redis_cluster):
        self.redis = redis_cluster
    
    def invalidate_cache(self, pattern):
        """Invalidate cache entries matching pattern across all nodes."""
        for node in self.redis.nodes:
            keys = node.keys(pattern)
            if keys:
                node.delete(*keys)
    
    def set_with_tags(self, key, value, tags, ttl=3600):
        """Set cache value with tags for group invalidation."""
        pipe = self.redis.pipeline()
        pipe.setex(key, ttl, value)
        
        # Add key to tag sets
        for tag in tags:
            pipe.sadd(f"tag:{tag}", key)
            pipe.expire(f"tag:{tag}", ttl)
        
        pipe.execute()
    
    def invalidate_by_tag(self, tag):
        """Invalidate all cache entries with specific tag."""
        keys = self.redis.smembers(f"tag:{tag}")
        if keys:
            pipe = self.redis.pipeline()
            pipe.delete(*keys)
            pipe.delete(f"tag:{tag}")
            pipe.execute()

# Usage in service
class CollegeService:
    def __init__(self):
        self.cache = DistributedCache(redis_cluster)
        self.db = CollegeDatabase()
    
    def update_college(self, college_id, update_data):
        # Update in database
        college = self.db.update_college(college_id, update_data)
        
        # Invalidate related cache entries
        self.cache.invalidate_by_tag(f"college:{college_id}")
        self.cache.invalidate_by_tag("college_list")
        
        # Publish event for other services
        event_publisher.publish('college.updated', {
            'college_id': college_id,
            'data': update_data
        })
        
        return college

# Conflict-free Replicated Data Types (CRDTs)
class GCounterCRDT:
    """Grow-only counter CRDT for distributed counting."""
    
    def __init__(self, node_id):
        self.node_id = node_id
        self.counters = {node_id: 0}
    
    def increment(self):
        self.counters[self.node_id] += 1
    
    def value(self):
        return sum(self.counters.values())
    
    def merge(self, other):
        for node_id, count in other.counters.items():
            self.counters[node_id] = max(
                self.counters.get(node_id, 0), 
                count
            )

# Usage for distributed view counting
class ViewCountService:
    def __init__(self, node_id):
        self.node_id = node_id
        self.view_counters = {}
    
    def increment_view(self, college_id):
        if college_id not in self.view_counters:
            self.view_counters[college_id] = GCounterCRDT(self.node_id)
        
        self.view_counters[college_id].increment()
    
    def get_view_count(self, college_id):
        if college_id in self.view_counters:
            return self.view_counters[college_id].value()
        return 0
    
    def sync_with_peer(self, peer_service):
        for college_id, counter in peer_service.view_counters.items():
            if college_id not in self.view_counters:
                self.view_counters[college_id] = GCounterCRDT(self.node_id)
            
            self.view_counters[college_id].merge(counter)
```

---

## 🔥 **SECTION 3: DEVOPS & CONTAINERIZATION (Questions 141-160)**

### **24. Docker & Containerization**

**Q116:** How do you containerize your Flask application with Docker?
**A:**
```dockerfile
# Multi-stage Dockerfile for production
FROM python:3.11-slim as builder

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Production stage
FROM python:3.11-slim as production

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy virtual environment from builder stage
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Set work directory
WORKDIR /app

# Copy application code
COPY --chown=appuser:appuser . .

# Switch to non-root user
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Expose port
EXPOSE 5000

# Run application with Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "120", "run_server:app"]
```

**Q117:** How do you implement Docker Compose for multi-service development?
**A:**
```yaml
# docker-compose.yml
version: '3.8'

services:
  # Database
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: college_comparison
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init-scripts:/docker-entrypoint-initdb.d
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis Cache
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Backend Application
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
      target: development
    environment:
      - FLASK_ENV=development
      - DATABASE_URL=postgresql://postgres:password@postgres:5432/college_comparison
      - REDIS_URL=redis://redis:6379/0
      - JWT_SECRET_KEY=dev-secret-key
    volumes:
      - ./backend:/app
      - backend_uploads:/app/uploads
    ports:
      - "5000:5000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    command: flask run --host=0.0.0.0 --debug

  # Frontend Application
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
      target: development
    environment:
      - VITE_API_BASE_URL=http://localhost:5000/api
    volumes:
      - ./frontend:/app
      - /app/node_modules
    ports:
      - "5173:5173"
    command: npm run dev -- --host

  # Elasticsearch for search
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.8.0
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
      - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
    volumes:
      - elasticsearch_data:/usr/share/elasticsearch/data
    ports:
      - "9200:9200"
    healthcheck:
      test: ["CMD-SHELL", "curl -f http://localhost:9200/_cluster/health || exit 1"]
      interval: 30s
      timeout: 10s
      retries: 5

  # Message Queue
  rabbitmq:
    image: rabbitmq:3-management-alpine
    environment:
      RABBITMQ_DEFAULT_USER: admin
      RABBITMQ_DEFAULT_PASS: password
    ports:
      - "5672:5672"
      - "15672:15672"
    volumes:
      - rabbitmq_data:/var/lib/rabbitmq
    healthcheck:
      test: ["CMD", "rabbitmq-diagnostics", "ping"]
      interval: 30s
      timeout: 10s
      retries: 5

  # Background Worker
  celery-worker:
    build:
      context: ./backend
      dockerfile: Dockerfile
      target: development
    environment:
      - DATABASE_URL=postgresql://postgres:password@postgres:5432/college_comparison
      - REDIS_URL=redis://redis:6379/0
      - CELERY_BROKER_URL=redis://redis:6379/1
    volumes:
      - ./backend:/app
    depends_on:
      - postgres
      - redis
      - rabbitmq
    command: celery -A src.celery_app worker --loglevel=info

  # Monitoring
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/dashboards:/etc/grafana/provisioning/dashboards
      - ./monitoring/grafana/datasources:/etc/grafana/provisioning/datasources

volumes:
  postgres_data:
  redis_data:
  elasticsearch_data:
  rabbitmq_data:
  backend_uploads:
  prometheus_data:
  grafana_data:

networks:
  default:
    driver: bridge
```

**Q118:** How do you implement Kubernetes deployment for your application?
**A:**
```yaml
# k8s/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: college-app

---
# k8s/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
  namespace: college-app
data:
  DATABASE_HOST: "postgres-service"
  DATABASE_NAME: "college_comparison"
  REDIS_HOST: "redis-service"
  FLASK_ENV: "production"

---
# k8s/secret.yaml
apiVersion: v1
kind: Secret
metadata:
  name: app-secrets
  namespace: college-app
type: Opaque
data:
  DATABASE_PASSWORD: cGFzc3dvcmQ=  # base64 encoded
  JWT_SECRET_KEY: c2VjcmV0LWtleQ==

---
# k8s/postgres-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: postgres
  namespace: college-app
spec:
  replicas: 1
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
      - name: postgres
        image: postgres:15-alpine
        env:
        - name: POSTGRES_DB
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: DATABASE_NAME
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: DATABASE_PASSWORD
        ports:
        - containerPort: 5432
        volumeMounts:
        - name: postgres-storage
          mountPath: /var/lib/postgresql/data
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
      volumes:
      - name: postgres-storage
        persistentVolumeClaim:
          claimName: postgres-pvc

---
# k8s/backend-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  namespace: college-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: backend
        image: college-app/backend:latest
        envFrom:
        - configMapRef:
            name: app-config
        - secretRef:
            name: app-secrets
        ports:
        - containerPort: 5000
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 5
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"

---
# k8s/backend-service.yaml
apiVersion: v1
kind: Service
metadata:
  name: backend-service
  namespace: college-app
spec:
  selector:
    app: backend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 5000
  type: ClusterIP

---
# k8s/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: app-ingress
  namespace: college-app
  annotations:
    kubernetes.io/ingress.class: "nginx"
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/rate-limit: "100"
spec:
  tls:
  - hosts:
    - api.college-app.com
    secretName: app-tls
  rules:
  - host: api.college-app.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: backend-service
            port:
              number: 80

---
# k8s/hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: backend-hpa
  namespace: college-app
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: backend
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

**Q119:** How do you implement CI/CD pipeline for your application?
**A:**
```yaml
# .github/workflows/ci-cd.yml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: college-app

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test_db
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432
      
      redis:
        image: redis:7
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 6379:6379

    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Cache pip dependencies
      uses: actions/cache@v3
      with:
        path: ~/.cache/pip
        key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
        restore-keys: |
          ${{ runner.os }}-pip-
    
    - name: Install dependencies
      run: |
        cd backend
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run linting
      run: |
        cd backend
        flake8 src/ --count --select=E9,F63,F7,F82 --show-source --statistics
        flake8 src/ --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
    
    - name: Run tests
      env:
        DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test_db
        REDIS_URL: redis://localhost:6379/0
        FLASK_ENV: testing
      run: |
        cd backend
        pytest tests/ -v --cov=src --cov-report=xml
    
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        file: ./backend/coverage.xml
        flags: backend
        name: codecov-umbrella

  security-scan:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Run Bandit Security Scan
      run: |
        cd backend
        pip install bandit
        bandit -r src/ -f json -o bandit-report.json
    
    - name: Run Safety Check
      run: |
        cd backend
        pip install safety
        safety check --json --output safety-report.json
    
    - name: Upload security reports
      uses: actions/upload-artifact@v3
      with:
        name: security-reports
        path: backend/*-report.json

  build-and-push:
    needs: [test, security-scan]
    runs-on: ubuntu-latest
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v2
    
    - name: Log in to Container Registry
      uses: docker/login-action@v2
      with:
        registry: ${{ env.REGISTRY }}
        username: ${{ github.actor }}
        password: ${{ secrets.GITHUB_TOKEN }}
    
    - name: Extract metadata
      id: meta
      uses: docker/metadata-action@v4
      with:
        images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
        tags: |
          type=ref,event=branch
          type=ref,event=pr
          type=sha,prefix={{branch}}-
          type=raw,value=latest,enable={{is_default_branch}}
    
    - name: Build and push Docker image
      uses: docker/build-push-action@v4
      with:
        context: ./backend
        push: true
        tags: ${{ steps.meta.outputs.tags }}
        labels: ${{ steps.meta.outputs.labels }}
        cache-from: type=gha
        cache-to: type=gha,mode=max

  deploy-staging:
    needs: build-and-push
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/develop'
    environment: staging
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Configure kubectl
      uses: azure/k8s-set-context@v1
      with:
        method: kubeconfig
        kubeconfig: ${{ secrets.KUBE_CONFIG }}
    
    - name: Deploy to staging
      run: |
        kubectl set image deployment/backend backend=${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:develop -n college-app-staging
        kubectl rollout status deployment/backend -n college-app-staging

  deploy-production:
    needs: build-and-push
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    environment: production
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Configure kubectl
      uses: azure/k8s-set-context@v1
      with:
        method: kubeconfig
        kubeconfig: ${{ secrets.KUBE_CONFIG }}
    
    - name: Deploy to production
      run: |
        kubectl set image deployment/backend backend=${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:latest -n college-app-prod
        kubectl rollout status deployment/backend -n college-app-prod
    
    - name: Run smoke tests
      run: |
        # Wait for deployment to be ready
        kubectl wait --for=condition=available --timeout=300s deployment/backend -n college-app-prod
        
        # Run smoke tests
        curl -f https://api.college-app.com/health || exit 1
        curl -f https://api.college-app.com/api/colleges?page=1&per_page=1 || exit 1

  notify:
    needs: [deploy-production]
    runs-on: ubuntu-latest
    if: always()
    
    steps:
    - name: Notify Slack
      uses: 8398a7/action-slack@v3
      with:
        status: ${{ job.status }}
        channel: '#deployments'
        webhook_url: ${{ secrets.SLACK_WEBHOOK }}
```

**Q120:** How do you implement infrastructure as code with Terraform?
**A:**
```hcl
# terraform/main.tf
terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.0"
    }
  }
  
  backend "s3" {
    bucket = "college-app-terraform-state"
    key    = "infrastructure/terraform.tfstate"
    region = "us-west-2"
  }
}

provider "aws" {
  region = var.aws_region
}

# VPC and Networking
module "vpc" {
  source = "terraform-aws-modules/vpc/aws"
  
  name = "${var.project_name}-vpc"
  cidr = "10.0.0.0/16"
  
  azs             = ["${var.aws_region}a", "${var.aws_region}b", "${var.aws_region}c"]
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]
  
  enable_nat_gateway = true
  enable_vpn_gateway = false
  enable_dns_hostnames = true
  enable_dns_support = true
  
  tags = {
    Environment = var.environment
    Project     = var.project_name
  }
}

# EKS Cluster
module "eks" {
  source = "terraform-aws-modules/eks/aws"
  
  cluster_name    = "${var.project_name}-${var.environment}"
  cluster_version = "1.27"
  
  vpc_id     = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets
  
  # EKS Managed Node Groups
  eks_managed_node_groups = {
    main = {
      min_size     = 2
      max_size     = 10
      desired_size = 3
      
      instance_types = ["t3.medium"]
      capacity_type  = "ON_DEMAND"
      
      k8s_labels = {
        Environment = var.environment
        NodeGroup   = "main"
      }
    }
  }
  
  tags = {
    Environment = var.environment
    Project     = var.project_name
  }
}

# RDS Database
resource "aws_db_subnet_group" "main" {
  name       = "${var.project_name}-${var.environment}-db-subnet-group"
  subnet_ids = module.vpc.private_subnets
  
  tags = {
    Name = "${var.project_name}-${var.environment}-db-subnet-group"
  }
}

resource "aws_db_instance" "postgres" {
  identifier = "${var.project_name}-${var.environment}-postgres"
  
  engine         = "postgres"
  engine_version = "15.3"
  instance_class = var.db_instance_class
  
  allocated_storage     = 20
  max_allocated_storage = 100
  storage_type         = "gp2"
  storage_encrypted    = true
  
  db_name  = "college_comparison"
  username = "postgres"
  password = var.db_password
  
  vpc_security_group_ids = [aws_security_group.rds.id]
  db_subnet_group_name   = aws_db_subnet_group.main.name
  
  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "sun:04:00-sun:05:00"
  
  skip_final_snapshot = var.environment != "production"
  deletion_protection = var.environment == "production"
  
  tags = {
    Environment = var.environment
    Project     = var.project_name
  }
}

# ElastiCache Redis
resource "aws_elasticache_subnet_group" "main" {
  name       = "${var.project_name}-${var.environment}-cache-subnet"
  subnet_ids = module.vpc.private_subnets
}

resource "aws_elasticache_replication_group" "redis" {
  replication_group_id       = "${var.project_name}-${var.environment}-redis"
  description                = "Redis cluster for ${var.project_name}"
  
  node_type            = var.redis_node_type
  port                 = 6379
  parameter_group_name = "default.redis7"
  
  num_cache_clusters = 2
  
  subnet_group_name  = aws_elasticache_subnet_group.main.name
  security_group_ids = [aws_security_group.redis.id]
  
  at_rest_encryption_enabled = true
  transit_encryption_enabled = true
  
  tags = {
    Environment = var.environment
    Project     = var.project_name
  }
}

# Security Groups
resource "aws_security_group" "rds" {
  name_prefix = "${var.project_name}-${var.environment}-rds-"
  vpc_id      = module.vpc.vpc_id
  
  ingress {
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = [module.vpc.vpc_cidr_block]
  }
  
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  
  tags = {
    Name = "${var.project_name}-${var.environment}-rds-sg"
  }
}

resource "aws_security_group" "redis" {
  name_prefix = "${var.project_name}-${var.environment}-redis-"
  vpc_id      = module.vpc.vpc_id
  
  ingress {
    from_port   = 6379
    to_port     = 6379
    protocol    = "tcp"
    cidr_blocks = [module.vpc.vpc_cidr_block]
  }
  
  tags = {
    Name = "${var.project_name}-${var.environment}-redis-sg"
  }
}

# S3 Bucket for file uploads
resource "aws_s3_bucket" "uploads" {
  bucket = "${var.project_name}-${var.environment}-uploads"
  
  tags = {
    Environment = var.project_name
    Project     = var.project_name
  }
}

resource "aws_s3_bucket_versioning" "uploads" {
  bucket = aws_s3_bucket.uploads.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "uploads" {
  bucket = aws_s3_bucket.uploads.id
  
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# CloudFront Distribution
resource "aws_cloudfront_distribution" "uploads" {
  origin {
    domain_name = aws_s3_bucket.uploads.bucket_regional_domain_name
    origin_id   = "S3-${aws_s3_bucket.uploads.bucket}"
    
    s3_origin_config {
      origin_access_identity = aws_cloudfront_origin_access_identity.uploads.cloudfront_access_identity_path
    }
  }
  
  enabled = true
  
  default_cache_behavior {
    allowed_methods        = ["DELETE", "GET", "HEAD", "OPTIONS", "PATCH", "POST", "PUT"]
    cached_methods         = ["GET", "HEAD"]
    target_origin_id       = "S3-${aws_s3_bucket.uploads.bucket}"
    compress               = true
    viewer_protocol_policy = "redirect-to-https"
    
    forwarded_values {
      query_string = false
      cookies {
        forward = "none"
      }
    }
  }
  
  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }
  
  viewer_certificate {
    cloudfront_default_certificate = true
  }
  
  tags = {
    Environment = var.environment
    Project     = var.project_name
  }
}

resource "aws_cloudfront_origin_access_identity" "uploads" {
  comment = "OAI for ${var.project_name} uploads bucket"
}

# Variables
variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-west-2"
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "college-app"
}

variable "db_instance_class" {
  description = "RDS instance class"
  type        = string
  default     = "db.t3.micro"
}

variable "db_password" {
  description = "Database password"
  type        = string
  sensitive   = true
}

variable "redis_node_type" {
  description = "ElastiCache node type"
  type        = string
  default     = "cache.t3.micro"
}

# Outputs
output "eks_cluster_endpoint" {
  value = module.eks.cluster_endpoint
}

output "eks_cluster_name" {
  value = module.eks.cluster_name
}

output "rds_endpoint" {
  value = aws_db_instance.postgres.endpoint
}

output "redis_endpoint" {
  value = aws_elasticache_replication_group.redis.primary_endpoint_address
}

output "s3_bucket_name" {
  value = aws_s3_bucket.uploads.bucket
}

output "cloudfront_domain" {
  value = aws_cloudfront_distribution.uploads.domain_name
}
```

---

*Continuing with the final sections covering System Design, Production Challenges, and Best Practices...*