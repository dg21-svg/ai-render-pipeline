use clap::{Parser, Subcommand};
use render_pipeline_rs::AsyncPipeline;

#[derive(Parser)]
#[command(name = "mistral-render")]
#[command(about = "Async Rust renderer for Mistral → Blender pipeline")]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

#[derive(Subcommand)]
enum Commands {
    /// Generate Blender code from prompt
    Generate { prompt: String },
    /// Render a scene (generate code + run Blender)
    Render { prompt: String },
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let cli = Cli::parse();
    let pipeline = AsyncPipeline::new();

    match cli.command {
        Commands::Generate { prompt } => {
            match pipeline.mistral_generate(&prompt).await {
                Ok(code) => println!("{}", code),
                Err(e) => eprintln!("Error: {}", e),
            }
        }
        Commands::Render { prompt } => {
            match pipeline.mistral_generate(&prompt).await {
                Ok(code) => {
                    match pipeline.render_blender(&code).await {
                        Ok(path) => println!("{}", path),
                        Err(e) => eprintln!("Render error: {}", e),
                    }
                }
                Err(e) => eprintln!("Generation error: {}", e),
            }
        }
    }

    Ok(())
}
