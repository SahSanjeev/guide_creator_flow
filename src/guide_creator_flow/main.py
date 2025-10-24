#!/usr/bin/env python
import json
import os
from typing import List, Dict
from pydantic import BaseModel, Field
from crewai import LLM
from crewai.flow.flow import Flow, listen, start
from guide_creator_flow.crews.content_crew.content_crew import ContentCrew

# Define our models for structured data
class Section(BaseModel):
    title: str = Field(description="Title of the section")
    description: str = Field(description="Brief description of what the section should cover")

class GuideOutline(BaseModel):
    title: str = Field(description="Title of the guide")
    introduction: str = Field(description="Introduction to the topic")
    target_audience: str = Field(description="Description of the target audience")
    sections: List[Section] = Field(description="List of sections in the guide")
    conclusion: str = Field(description="Conclusion or summary of the guide")

# Define our flow state
class GuideCreatorState(BaseModel):
    topic: str = ""
    audience_level: str = ""
    guide_outline: GuideOutline = None
    sections_content: Dict[str, str] = {}

class GuideCreatorFlow(Flow[GuideCreatorState]):
    """Flow for creating a comprehensive guide on any topic"""

    @start()
    def get_user_input(self):
        """Get input from the user about the guide topic and audience"""
        print("\n=== Create Your Comprehensive Guide ===\n")

        # Get user input
        self.state.topic = input("What topic would you like to create a guide for? ")

        # Get audience level with validation
        while True:
            audience = input("Who is your target audience? (beginner/intermediate/advanced) ").lower()
            if audience in ["beginner", "intermediate", "advanced"]:
                self.state.audience_level = audience
                break
            print("Please enter 'beginner', 'intermediate', or 'advanced'")

        print(f"\nCreating a guide on {self.state.topic} for {self.state.audience_level} audience...\n")
        return self.state

    @listen(get_user_input)
    def create_guide_outline(self, state):
        """Create a structured outline for the guide using a direct LLM call"""
        print("Creating guide outline...")

        # Initialize the LLM
        llm = LLM(model="openai/gpt-4.1", response_format=GuideOutline)

        # Create the messages for the outline
        messages = [
            {"role": "system", "content": "You are a helpful assistant designed to output JSON."},
            {"role": "user", "content": f"""
            Create a detailed outline for a comprehensive guide on "{state.topic}" for {state.audience_level} level learners.

            The outline should include:
            1. A compelling title for the guide
            2. An introduction to the topic
            3. 4-6 main sections that cover the most important aspects of the topic
            4. A conclusion or summary

            For each section, provide a clear title and a brief description of what it should cover.
            """}
        ]

        # Make the LLM call with JSON response format
        response = llm.call(messages=messages)

        # Parse the JSON response
        outline_dict = json.loads(response)
        self.state.guide_outline = GuideOutline(**outline_dict)

        # Ensure output directory exists before saving
        os.makedirs("output", exist_ok=True)

        # Save the outline to a file
        with open("output/guide_outline.json", "w", encoding='utf-8') as f:
            json.dump(outline_dict, f, indent=2, ensure_ascii=False)

        print(f"Guide outline created with {len(self.state.guide_outline.sections)} sections")
        return self.state.guide_outline

    @listen(create_guide_outline)
    def write_and_compile_guide(self, outline):
        """Write all sections and compile the guide"""
        print("Writing guide sections and compiling...")
        completed_sections = []

        # Process sections one by one to maintain context flow
        for section in outline.sections:
            print(f"Processing section: {section.title}")

            # Build context from previous sections
            previous_sections_text = ""
            if completed_sections:
                previous_sections_text = "# Previously Written Sections\n\n"
                for title in completed_sections:
                    previous_sections_text += f"## {title}\n\n"
                    previous_sections_text += self.state.sections_content.get(title, "") + "\n\n"
            else:
                previous_sections_text = "No previous sections written yet."

            # Run the content crew for this section
            result = ContentCrew().crew().kickoff(inputs={
                "section_title": section.title,
                "section_description": section.description,
                "audience_level": self.state.audience_level,
                "previous_sections": previous_sections_text,
                "draft_content": ""
            })

            # Store the content
            self.state.sections_content[section.title] = result.raw
            completed_sections.append(section.title)
            print(f"Section completed: {section.title}")

        # Compile the final guide
        guide_content = f"# {outline.title}\n\n"
        guide_content += f"## Introduction\n\n{outline.introduction}\n\n"

        # Add each section in order
        for section in outline.sections:
            section_content = self.state.sections_content.get(section.title, "")
            guide_content += f"\n\n{section_content}\n\n"

        # Add conclusion
        guide_content += f"## Conclusion\n\n{outline.conclusion}\n\n"

        # Save the guide
        with open("output/complete_guide.md", "w", encoding='utf-8') as f:
            f.write(guide_content)

        print("\nComplete guide compiled and saved to output/complete_guide.md")
        return "Guide creation completed successfully"

def kickoff():
    """Run the guide creator flow"""
    GuideCreatorFlow().kickoff()
    print("\n=== Flow Complete ===")
    print("Your comprehensive guide is ready in the output directory.")
    print("Open output/complete_guide.md to view it.")

def plot():
    """Generate a visualization of the flow"""
    flow = GuideCreatorFlow()
    flow.plot("guide_creator_flow")
    print("Flow visualization saved to guide_creator_flow.html")


def setup_rag():
    """Setup RAG configuration with fallback to ChromaDB if Qdrant is not available"""
    try:
        from crewai.rag.config.utils import set_rag_config, get_rag_client, clear_rag_config
        
        # First try ChromaDB (default)
        try:
            from crewai.rag.chromadb.config import ChromaDBConfig
            set_rag_config(ChromaDBConfig())
            client = get_rag_client()
            print("Using ChromaDB for RAG")
            return client
            
        except Exception as e:
            print(f"ChromaDB initialization failed: {e}")
            
        # Fallback to Qdrant if available
        try:
            import qdrant_client  # This will raise ImportError if not installed
            from crewai.rag.qdrant.config import QdrantConfig
            set_rag_config(QdrantConfig())
            client = get_rag_client()
            print("Using Qdrant for RAG")
            return client
            
        except ImportError:
            print("Qdrant client not installed. Install with: pip install qdrant-client")
        except Exception as e:
            print(f"Qdrant initialization failed: {e}")
            
        print("No RAG backend available. Some features may be limited.")
        return None
        
    except Exception as e:
        print(f"Error initializing RAG: {e}")
        return None

from crewai import Agent, Task, Crew, Process, LLM
from crewai.knowledge.source.string_knowledge_source import StringKnowledgeSource

# Create a knowledge source
content = "Users name is John. He is 30 years old and lives in San Francisco."
string_source = StringKnowledgeSource(content=content)

# Create an LLM with a temperature of 0 to ensure deterministic outputs
llm = LLM(model="gpt-4o-mini", temperature=0)

# Create an agent with the knowledge store
agent = Agent(
    role="About User",
    goal="You know everything about the user.",
    backstory="You are a master at understanding people and their preferences.",
    verbose=True,
    allow_delegation=False,
    llm=llm,
)

task = Task(
    description="Answer the following questions about the user: {question}",
    expected_output="An answer to the question.",
    agent=agent,
)

crew = Crew(
    agents=[agent],
    tasks=[task],
    verbose=True,
    process=Process.sequential,
    knowledge_sources=[string_source], # Enable knowledge by adding the sources here
)

def test_knowledge():
    """Test the knowledge integration with CrewAI"""
    try:
        from crewai import LLM, Agent, Crew, Process, Task
        from crewai.knowledge.source.crew_docling_source import CrewDoclingSource
        
        print("\n=== Testing Knowledge Integration ===\n")
        
        # Create a knowledge source from web content
        print("Loading knowledge sources...")
        content_source = CrewDoclingSource(
            file_paths=[
                "https://lilianweng.github.io/posts/2024-11-28-reward-hacking",
                "https://lilianweng.github.io/posts/2024-07-07-hallucination",
            ],
        )
        
        # Create an LLM with a temperature of 0 to ensure deterministic outputs
        llm = LLM(model="gpt-4.1", temperature=0)
        
        # Create an agent with the knowledge store
        print("Initializing agent...")
        agent = Agent(
            role="Research Assistant",
            goal="Provide accurate information about AI research papers",
            backstory="You are an AI research assistant with deep knowledge of AI safety and machine learning papers.",
            verbose=True,
            allow_delegation=False,
            llm=llm,
        )
        
        # Define the task
        task = Task(
            description="""
            Answer the following question about the provided research papers.
            Be specific and include relevant details from the source material.
            
            Question: {question}
            """,
            expected_output="A detailed, well-structured answer with relevant citations.",
            agent=agent,
        )
        
        # Create the crew
        crew = Crew(
            agents=[agent],
            tasks=[task],
            verbose=True,
            process=Process.sequential,
            knowledge_sources=[content_source],
        )
        
        # Test question
        question = "What is reward hacking in AI systems? Provide key insights from the paper."
        print(f"\nQuestion: {question}")
        print("Processing...\n")
        
        # Execute the task
        result = crew.kickoff(inputs={"question": question})
        
        print("\n=== Answer ===")
        print(result)
        return True
        
    except Exception as e:
        print(f"Error testing knowledge: {str(e)}")
        return False


if __name__ == "__main__":
    # Initialize RAG
    rag_client = setup_rag()
    
    # Uncomment one of the following lines to choose what to run:
    # 1. Run the knowledge test
    test_knowledge()
    
    # 2. Or run the full guide creator flow
    # kickoff()