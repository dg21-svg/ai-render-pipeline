use render_pipeline_rs::AsyncPipeline;
use std::io::Read;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut prompt = String::new();
    std::io::stdin().read_to_string(&mut prompt)?;
    let prompt = prompt.trim();

    let pipeline = AsyncPipeline::new();

    eprintln!("[*] Generating Blender code...");
    let code = pipeline.mistral_generate(prompt).await?;
    eprintln!("[✓] Generated {} chars", code.len());

    eprintln!("[*] Rendering with Blender...");
    let path = pipeline.render_blender(&code).await?;
    eprintln!("[✓] Rendered: {}", path);

    // Output path to stdout for capture
    println!("{}", path);

    Ok(())
}
