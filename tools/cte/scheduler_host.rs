//! Explicit local capacity measurement. No guest host grants or worker overrides.
use ace_av::modules::packages::PackageAvTarget;
use ace_av_core::{
    av::{execute_program_platform, CancelFlag, ExecLimits},
    contract::{ExecOutcome, Value},
    platform_io::CapturePlatformIo,
};
use ace_core::{
    runtime_contract::sha256_hex,
    source::{
        cst::FrontBudget,
        packages::{unit_key, PackageModuleInput},
    },
};
use ace_source_query::modules::packages::compile_package_product_auto_prepared;
use serde_json::json;
use std::{
    env,
    error::Error,
    fs,
    path::PathBuf,
    time::{Duration, Instant},
};

fn main() -> Result<(), Box<dyn Error>> {
    let args: Vec<_> = env::args_os().skip(1).map(PathBuf::from).collect();
    let [root, store] = args.as_slice() else {
        return Err("usage: scheduler-host <flat Auto project> <fresh store>".into());
    };
    if store.exists() {
        return Err("supply a fresh store path for a cold measurement".into());
    }
    let mut files = fs::read_dir(root)?.collect::<Result<Vec<_>, _>>()?;
    files.sort_by_key(|file| file.file_name());
    let mut inputs = Vec::new();
    let mut identity = String::new();
    for file in files {
        let name = file.file_name().into_string().map_err(|_| "bad filename")?;
        let id = name.strip_suffix(".at").ok_or("expected .at files only")?;
        if !file.file_type()?.is_file()
            || id.is_empty()
            || !id
                .bytes()
                .enumerate()
                .all(|(i, c)| c.is_ascii_alphabetic() || c == b'_' || (i > 0 && c.is_ascii_digit()))
        {
            return Err(format!("invalid module: {name}").into());
        }
        let source = fs::read_to_string(file.path())?;
        identity.push_str(&format!("{name}\0{}\0", sha256_hex(source.as_bytes())));
        inputs.push(PackageModuleInput {
            package: "auto".into(),
            version: "0".into(),
            id: id.into(),
            source,
            provider: None,
        });
    }
    if !inputs.iter().any(|input| input.id == "main") {
        return Err("missing main.at".into());
    }
    let caps = [
        "ac.source.language.av/v1",
        "cte.meta.fields/v1",
        "cte.meta.methods/v1",
    ]
    .map(String::from);
    let started = Instant::now();
    let program = compile_package_product_auto_prepared(
        &inputs,
        &unit_key("auto", "main"),
        &caps,
        FrontBudget::WORK_OWNED_64MIB,
        |bound| {
            // The binder already expanded ct_registry. Match the worker's
            // prepare_ct for these caps: standalone scalar # sites are forbidden.
            if let Some((_, span)) =
                ace_source_cte::schedule::all_hash_sites(&bound.program).first()
            {
                use ace_core::atom_text::{Diagnostic, Stage};
                return Err(vec![Diagnostic::new(
                    Stage::Bind,
                    "source.cte.capability",
                    "a compile-time expression requires ac.source.cte.scalar/v1",
                    *span,
                )]);
            }
            Ok(())
        },
    )
    .map_err(|diagnostics| format!("{diagnostics:?}"))?;
    let target = PackageAvTarget::cold(store, &program)?;
    let compile_ms = started.elapsed().as_secs_f64() * 1000.0;
    let limits = ExecLimits {
        max_steps: 30_000_000,
        max_slot_bytes: 64 * 1024 * 1024,
        wall: Duration::from_secs(6),
        ..ExecLimits::default()
    };
    let started = Instant::now();
    let (outcome, trace, _) = execute_program_platform(
        &target.current,
        &limits,
        &CancelFlag::default(),
        &[],
        None,
        &mut CapturePlatformIo::default(),
    )
    .map_err(|err| format!("{}: {}", err.code, err.message))?;
    let execute_ms = started.elapsed().as_secs_f64() * 1000.0;
    let ExecOutcome::Success {
        value: Value::I32(value),
        steps,
    } = outcome
    else {
        return Err(format!("expected successful integer result, got {outcome:?}").into());
    };
    println!(
        "{}",
        json!({
            "source_hash":sha256_hex(identity.as_bytes()),
            "value":value, "runtime_calls":trace.call_frame_commits, "steps":steps,
            "compile_ms":compile_ms,"execute_ms":execute_ms,
            "peak_slot_bytes":trace.peak_slot_bytes,
            "limits":{"max_steps":limits.max_steps,"max_slot_bytes":limits.max_slot_bytes,"wall_ms":limits.wall.as_millis()}
        })
    );
    Ok(())
}
