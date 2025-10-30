from session_orchestrator import SessionOrchestrator

def main():
    pipelex = SessionOrchestrator()
    try:
        pipelex.run()
    except KeyboardInterrupt:
        print("Shutting down...")
        pipelex.gemini_live.close()

if __name__ == "__main__":
    main()
