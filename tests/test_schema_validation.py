import pytest
import sys
import os
import json
from typing import List, Optional
from enum import Enum

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from server import get_claude_response, Message
from pydantic import BaseModel


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Address(BaseModel):
    street: str
    city: str
    country: str
    postal_code: str


class Contact(BaseModel):
    email: str
    phone: Optional[str] = None
    address: Address


class Project(BaseModel):
    id: int
    name: str
    description: str
    priority: Priority
    tags: List[str]
    is_active: bool
    budget: Optional[float] = None


class Person(BaseModel):
    """Nested Pydantic model for testing schema validation"""

    name: str
    age: int
    contact: Contact
    projects: List[Project]
    bio: Optional[str] = None


@pytest.mark.asyncio
async def test_schema_validation():
    """Test Claude CLI with JSON schema validation using nested Pydantic model"""

    # Create test messages asking for a person
    messages = [
        Message(
            role="user",
            content="Create a fictional person with their contact info and 2 projects. Make it realistic but creative.",
        )
    ]

    # Generate JSON schema from Pydantic model
    schema = Person.model_json_schema()

    print("\n" + "=" * 50)
    print("PYDANTIC MODEL SCHEMA:")
    print("=" * 50)
    print(json.dumps(schema, indent=2))
    print("=" * 50)

    # Call Claude with schema validation
    response_text = await get_claude_response(messages, schema)

    print("\nCLAUDE CLI RESPONSE (JSON):")
    print("=" * 50)
    print(response_text)
    print("=" * 50)

    # Parse the response JSON
    try:
        response_data = json.loads(response_text)
        print("\nPARSED JSON DATA:")
        print("=" * 50)
        print(json.dumps(response_data, indent=2))
        print("=" * 50)
    except json.JSONDecodeError as e:
        pytest.fail(f"Response is not valid JSON: {e}\nResponse: {response_text}")

    # Validate with Pydantic
    try:
        person = Person.model_validate(response_data)
        print("\nPYDANTIC VALIDATION SUCCESS:")
        print("=" * 50)
        print(f"Person Name: {person.name}")
        print(f"Age: {person.age}")
        print(f"Email: {person.contact.email}")
        print(f"City: {person.contact.address.city}")
        print(f"Number of Projects: {len(person.projects)}")
        if person.projects:
            print(
                f"First Project: {person.projects[0].name} (Priority: {person.projects[0].priority})"
            )
        print("=" * 50)

        # Additional assertions
        assert person.name, "Person must have a name"
        assert person.age > 0, "Age must be positive"
        assert "@" in person.contact.email, "Email must be valid"
        assert len(person.projects) >= 2, "Must have at least 2 projects"
        assert all(
            project.id > 0 for project in person.projects
        ), "All project IDs must be positive"

    except Exception as e:
        pytest.fail(f"Pydantic validation failed: {e}\nResponse: {response_text}")


@pytest.mark.asyncio
async def test_schema_validation_simple():
    """Test with a simpler schema for comparison"""

    class SimpleResponse(BaseModel):
        answer: str
        confidence: float
        explanation: str

    messages = [
        Message(
            role="user",
            content="What is the capital of France? Provide your confidence as a number between 0 and 1.",
        )
    ]

    schema = SimpleResponse.model_json_schema()

    print("\n" + "=" * 50)
    print("SIMPLE SCHEMA:")
    print("=" * 50)
    print(json.dumps(schema, indent=2))
    print("=" * 50)

    response_text = await get_claude_response(messages, schema)

    print("\nCLAUDE CLI RESPONSE (SIMPLE):")
    print("=" * 50)
    print(response_text)
    print("=" * 50)

    # Parse and validate
    try:
        response_data = json.loads(response_text)
        simple_response = SimpleResponse.model_validate(response_data)

        print("\nVALIDATED SIMPLE RESPONSE:")
        print("=" * 50)
        print(f"Answer: {simple_response.answer}")
        print(f"Confidence: {simple_response.confidence}")
        print(f"Explanation: {simple_response.explanation}")
        print("=" * 50)

        # Assertions
        assert "paris" in simple_response.answer.lower(), "Answer should mention Paris"
        assert (
            0 <= simple_response.confidence <= 1
        ), "Confidence should be between 0 and 1"
        assert simple_response.explanation, "Should have an explanation"

    except Exception as e:
        pytest.fail(f"Simple schema validation failed: {e}\nResponse: {response_text}")
