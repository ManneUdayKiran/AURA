# Contributing to AURA

We welcome contributions from the community! This document provides guidelines for contributing to the AURA project.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Contributions](#making-contributions)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)

## 🤝 Code of Conduct

This project adheres to a code of conduct. By participating, you are expected to uphold this code:

- Use welcoming and inclusive language
- Be respectful of differing viewpoints and experiences
- Gracefully accept constructive criticism
- Focus on what is best for the community
- Show empathy towards other community members

## 🚀 Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/aura.git
   cd aura
   ```
3. **Create a branch** for your feature:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 🛠️ Development Setup

### Prerequisites
- Node.js 18+
- Python 3.9+
- MongoDB
- Git

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend Setup
```bash
cd frontend
npm install
```

### Environment Configuration
Create `.env` files in both `backend/` and `frontend/` directories. See `README.md` for required variables.

## 🔄 Making Contributions

### Types of Contributions

1. **Bug Fixes**: Fix existing issues
2. **Features**: Add new functionality
3. **Documentation**: Improve or add documentation
4. **Tests**: Add or improve test coverage
5. **Refactoring**: Improve code quality

### Before You Start

1. **Check existing issues** to see if your idea is already being worked on
2. **Create an issue** for new features or significant changes
3. **Discuss your approach** in the issue before starting work

## 📝 Pull Request Process

1. **Update documentation** if your changes affect user-facing functionality
2. **Add tests** for new features or bug fixes
3. **Ensure all tests pass**:
   ```bash
   # Backend tests
   cd backend && python -m pytest
   
   # Frontend tests
   cd frontend && npm test
   ```
4. **Follow the commit message format**:
   ```
   type(scope): subject
   
   body (optional)
   
   footer (optional)
   ```
   
   Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

5. **Create a pull request** with:
   - Clear title and description
   - Reference to related issues
   - Screenshots for UI changes
   - Test results

## 📖 Coding Standards

### Python (Backend)
- Follow PEP 8 style guide
- Use type hints where appropriate
- Write docstrings for functions and classes
- Maximum line length: 100 characters

### TypeScript/React (Frontend)
- Use TypeScript for all new code
- Follow React best practices
- Use functional components with hooks
- Use Ant Design components consistently

### General Guidelines
- Write self-documenting code
- Use meaningful variable and function names
- Keep functions small and focused
- Add comments for complex logic

## 🧪 Testing Guidelines

### Backend Testing
- Write unit tests for new functions
- Use pytest for testing framework
- Aim for >80% code coverage
- Test both success and error cases

### Frontend Testing
- Write component tests using React Testing Library
- Test user interactions and edge cases
- Mock external dependencies
- Test accessibility features

### Integration Testing
- Test API endpoints with real database interactions
- Test authentication flows
- Verify third-party integrations

## 🏷️ Issue Labels

- `bug`: Something isn't working
- `enhancement`: New feature or request
- `documentation`: Improvements or additions to docs
- `good-first-issue`: Good for newcomers
- `help-wanted`: Extra attention is needed
- `priority-high`: High priority issue
- `priority-low`: Low priority issue

## 📚 Resources

- [React Documentation](https://reactjs.org/docs/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [TypeScript Documentation](https://www.typescriptlang.org/docs/)

## ❓ Getting Help

- **GitHub Issues**: For bugs and feature requests
- **Discussions**: For questions and general discussion
- **Email**: For security-related issues

## 🙏 Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes for significant contributions
- Special mentions in project documentation

Thank you for contributing to AURA! 🚀