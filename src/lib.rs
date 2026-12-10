use reqwest::Client;
use serde_json::json;
use std::sync::Arc;
use thiserror::Error;
use tokio::process::Command;

#[derive(Error, Debug)]
pub enum PipelineError {
    #[error("HTTP error: {0}")]
    Http(#[from] reqwest::Error),
    #[error("IO error: {0}")]
    Io(#[from] std::io::Error),
    #[error("Render error: {0}")]
    Render(String),
    #[error("Code generation failed: {0}")]
    CodeGen(String),
}

pub struct AsyncPipeline {
    client: Arc<Client>,
}

impl AsyncPipeline {
    pub fn new() -> Self {
        Self {
            client: Arc::new(Client::new()),
        }
    }

    pub async fn mistral_generate(&self, prompt: &str) -> Result<String, PipelineError> {
        let request = json!({
            "model": "mistral:7b",
            "prompt": format!(
                "Generate ONLY valid Blender Python code. No explanations, no comments.\n\
                 Create scene: {}\n\n\
                 Your code MUST:\n\
                 1. Start with: import bpy\n\
                 2. Set output: bpy.context.scene.render.filepath = '/tmp/blender_output.png'\n\
                 3. Clear scene: bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()\n\
                 4. Create geometry using ONLY these valid operators:\n\
                    - bpy.ops.mesh.primitive_cube_add()\n\
                    - bpy.ops.mesh.primitive_uv_sphere_add()\n\
                    - bpy.ops.mesh.primitive_cylinder_add()\n\
                    - bpy.ops.mesh.primitive_plane_add()\n\
                    NO OTHER OPERATORS. Use materials/rotation instead of different primitives.\n\
                 5. Add lighting: bpy.ops.object.light_add(type='SUN')\n\
                 6. Add camera: bpy.ops.object.camera_add(); bpy.context.scene.camera = bpy.context.object\n\
                 7. End with: bpy.ops.render.render(write_still=True)\n\n\
                 Code only:",
                prompt
            ),
            "stream": true
        });

        let response = self
            .client
            .post("http://127.0.0.1:11434/api/generate")
            .json(&request)
            .send()
            .await?;

        let text = response.text().await?;
        let mut code = String::new();

        for line in text.lines() {
            if let Ok(json) = serde_json::from_str::<serde_json::Value>(line) {
                if let Some(chunk) = json.get("response").and_then(|v| v.as_str()) {
                    code.push_str(chunk);
                }
            }
        }

        code = code.trim().to_string();
        if code.starts_with("```") {
            code = code[3..].trim_start_matches('\n').to_string();
        }
        if code.ends_with("```") {
            code = code[..code.len() - 3].trim_end_matches('\n').to_string();
        }

        if code.contains("import bpy") && code.len() > 300 {
            Ok(code)
        } else {
            Err(PipelineError::CodeGen(format!(
                "Invalid code generated ({} chars)",
                code.len()
            )))
        }
    }

    pub async fn render_blender(&self, script_code: &str) -> Result<String, PipelineError> {
        let render_uuid = uuid::Uuid::new_v4();
        let temp_script = format!("/tmp/blender_script_{}.py", render_uuid);
        let output_path = format!("/tmp/blender_output_{}.png", render_uuid);

        // Replace hardcoded output path in script with unique path for this render
        let script_modified = script_code
            .replace(
                "bpy.context.scene.render.filepath = '/tmp/blender_output.png'",
                &format!("bpy.context.scene.render.filepath = '{}'", output_path),
            );

        tokio::fs::write(&temp_script, script_modified.trim())
            .await
            .map_err(|e| PipelineError::Io(e))?;

        // Restrict temp script to owner only (0600)
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            tokio::fs::set_permissions(&temp_script, std::fs::Permissions::from_mode(0o600))
                .await
                .map_err(|e| PipelineError::Io(e))?;
        }

        let output = Command::new("blender")
            .arg("-b")
            .arg("-P")
            .arg(&temp_script)
            .output()
            .await
            .map_err(|e| PipelineError::Io(e))?;

        if !tokio::fs::try_exists(&output_path)
            .await
            .unwrap_or(false)
        {
            let stderr = String::from_utf8_lossy(&output.stderr);
            Err(PipelineError::Render(format!(
                "Blender failed: {}",
                stderr
            )))
        } else {
            let metadata = tokio::fs::metadata(&output_path)
                .await
                .map_err(|e| PipelineError::Io(e))?;
            if metadata.len() < 1000 {
                Err(PipelineError::Render(format!(
                    "Output invalid (size: {} bytes)",
                    metadata.len()
                )))
            } else {
                Ok(output_path)
            }
        }
    }
}
