use clap::Parser;
use render_pipeline_rs::AsyncPipeline;

#[derive(Parser)]
#[command(name = "mistral-render")]
#[command(about = "Async Rust renderer: Mistral → Blender → PNG")]
struct Cli {
    /// Scene description prompt
    prompt: String,
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let cli = Cli::parse();
    let pipeline = AsyncPipeline::new();

    eprintln!("[*] Generating Blender code for: {}", cli.prompt);
    let code = pipeline.mistral_generate(&cli.prompt).await?;
    eprintln!("[✓] Generated {} chars", code.len());

    eprintln!("[*] Rendering with Blender...");
    let path = pipeline.render_blender(&code).await?;
    eprintln!("[✓] Rendered: {}", path);

    // Output path to stdout for capture
    println!("{}", path);

    Ok(())
}
