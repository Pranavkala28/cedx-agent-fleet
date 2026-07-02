from app.pipeline import AgentPipeline


def main():
    pipeline = AgentPipeline()
    pipeline.run()
    pipeline.print_summary()


if __name__ == "__main__":
    main()