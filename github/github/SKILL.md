---
name: github
description: "Complete GitHub integration for Hermes Agent — authentication, repository management, PR lifecycle, code review, issues, and workflow automation. Use this skill for any GitHub-related task instead of the narrow siblings."
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [GitHub, Git, PRs, Issues, Repos, CI/CD, Automation]
    umbrella: true
    consolidated_from: [github-auth, github-code-review, github-issues, github-pr-workflow, github-repo-management]
---

# GitHub Umbrella Skill

This is the class-level skill for all GitHub operations. It replaces the previous narrow skills (github-auth, github-code-review, github-issues, github-pr-workflow, github-repo-management) which have been absorbed as subsections and references.

## Quick Start / Auth Detection

(See references/github-auth.md for full details)

## PR Lifecycle

(See references/github-pr-workflow.md for full details)

## Code Review

(See references/github-code-review.md for full details)

## Issues Management

(See references/github-issues.md for full details)

## Repository Management

(See references/github-repo-management.md for full details)

## Safe Push & Other Operations

(See references/github-safe-push.md and other references)

All workflows now live under this single entry point for better discoverability. The original narrow skills have been archived.
