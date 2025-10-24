# Guide Creator Flow with CrewAI

🚀 An AI-powered guide generation system that creates comprehensive, well-structured guides on any topic using CrewAI's multi-agent framework.

## Features

- **Topic Customization**: Generate guides on any subject
- **Audience Targeting**: Create content for beginners, intermediate, or advanced readers
- **Structured Output**: Well-organized markdown output with clear sections
- **AI-Powered**: Leverages advanced language models for high-quality content generation
- **Extensible Architecture**: Easy to modify and extend for different use cases

## Demo

[Add a short GIF or screenshot here showing the tool in action]

## Installation

1. **Prerequisites**:
   - Python >=3.10 <3.14
   - [UV](https://docs.astral.sh/uv/) for dependency management

2. **Set up the environment**:
   ```bash
   # Install UV if you haven't already
   pip install uv
   
   # Clone the repository
   git clone https://github.com/yourusername/guide-creator-flow.git
   cd guide-creator-flow
   
   # Install dependencies
   crewai install
   ```

## Usage

1. Run the guide creator:
   ```bash
   crewai flow kickoff
   ```

2. Follow the prompts to enter your topic and target audience

3. Find your generated guide in the `output` directory

## How It Works

The system uses multiple AI agents working together:
- **Researcher**: Gathers information about the topic
- **Content Writer**: Creates engaging, well-structured content
- **Reviewer**: Ensures quality and consistency

## Customization

Edit the configuration files in `src/guide_creator_flow/crews/content_crew/config/` to:
- Adjust AI model parameters
- Modify content style and tone
- Add custom templates

## Contributing

Contributions are welcome! Please read our [contributing guidelines](CONTRIBUTING.md) for details.

## License

[Your chosen license, e.g., MIT License]

---

Built with ❤️ using [CrewAI](https://crewai.com)

### Customizing

**Add your `OPENAI_API_KEY` into the `.env` file**

- Modify `src/guide_creator_flow/config/agents.yaml` to define your agents
- Modify `src/guide_creator_flow/config/tasks.yaml` to define your tasks
- Modify `src/guide_creator_flow/crew.py` to add your own logic, tools and specific args
- Modify `src/guide_creator_flow/main.py` to add custom inputs for your agents and tasks

## Running the Project

To kickstart your flow and begin execution, run this from the root folder of your project:

```bash
crewai run
```

This command initializes the guide_creator_flow Flow as defined in your configuration.

This example, unmodified, will run the create a `report.md` file with the output of a research on LLMs in the root folder.

## Understanding Your Crew

The guide_creator_flow Crew is composed of multiple AI agents, each with unique roles, goals, and tools. These agents collaborate on a series of tasks, defined in `config/tasks.yaml`, leveraging their collective skills to achieve complex objectives. The `config/agents.yaml` file outlines the capabilities and configurations of each agent in your crew.

## Support

For support, questions, or feedback regarding the {{crew_name}} Crew or crewAI.

- Visit our [documentation](https://docs.crewai.com)
- Reach out to us through our [GitHub repository](https://github.com/joaomdmoura/crewai)
- [Join our Discord](https://discord.com/invite/X4JWnZnxPb)
- [Chat with our docs](https://chatg.pt/DWjSBZn)

Let's create wonders together with the power and simplicity of crewAI.
