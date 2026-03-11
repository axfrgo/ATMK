//! Hardware Accelerator Interface: Device-agnostic stubs for FPGA/ASIC acceleration
//!
//! In v1.0, these are pure software implementations.
//! In v2.0, these will be replaced with actual GPU/FPGA kernels.
//! No software locks prevent hardware replacement.

use serde::{Deserialize, Serialize};

#[derive(Clone, Debug, Serialize, Deserialize)]
pub enum AcceleratorType {
    None,
    GPUCuda,
    GPUHip,
    FPGA,
    ASIC,
}

/// Hardware accelerator interface (vendor-neutral)
pub trait VectorIndexAccelerator: Send + Sync {
    /// Index a vector embedding. In hardware, this would be a GPU kernel.
    fn index_vector(&self, vec_id: u64, vector: &[f32]) -> anyhow::Result<()>;

    /// Query top-k neighbors. In hardware, this would be a parallel LSH kernel.
    fn query_neighbors(
        &self,
        query: &[f32],
        k: usize,
        threshold: f64,
    ) -> anyhow::Result<Vec<(u64, f64)>>;
}

/// Software implementation (v1.0 default)
pub struct SoftwareVectorIndexer;

impl VectorIndexAccelerator for SoftwareVectorIndexer {
    fn index_vector(&self, _vec_id: u64, _vector: &[f32]) -> anyhow::Result<()> {
        // Stub: in production, this would insert into LSH hash table
        Ok(())
    }

    fn query_neighbors(
        &self,
        _query: &[f32],
        _k: usize,
        _threshold: f64,
    ) -> anyhow::Result<Vec<(u64, f64)>> {
        // Stub: in production, this would return top-k similar vectors
        Ok(vec![])
    }
}

/// Compression engine interface
pub trait TelemetryCompressor: Send + Sync {
    /// Compress an ATF to bytes. Hardware: SIMD codec on FPGA.
    fn compress(&self, frame_json: &str) -> anyhow::Result<Vec<u8>>;

    /// Decompress bytes back to ATF JSON. Hardware: parallel decompression.
    fn decompress(&self, compressed: &[u8]) -> anyhow::Result<String>;
}

/// Stub software compressor
pub struct SoftwareCompressor;

impl TelemetryCompressor for SoftwareCompressor {
    fn compress(&self, frame_json: &str) -> anyhow::Result<Vec<u8>> {
        // Stub: in production, would use DEFLATE or similar
        Ok(frame_json.as_bytes().to_vec())
    }

    fn decompress(&self, compressed: &[u8]) -> anyhow::Result<String> {
        // Stub
        Ok(String::from_utf8(compressed.to_vec())?)
    }
}

/// Detector for available hardware
pub struct HardwareDetector;

impl HardwareDetector {
    pub fn detect_accelerator() -> AcceleratorType {
        // Stub: would check for CUDA, HIP, FPGA SDKs at runtime
        AcceleratorType::None
    }

    pub fn available_memory_gb() -> u64 {
        // Stub: would query system memory
        32
    }
}

/// Hardware feature flags for compile-time selection
pub fn is_fpga_acceleration_enabled() -> bool {
    cfg!(feature = "fpga-acceleration")
}

pub fn is_hardware_mock_enabled() -> bool {
    cfg!(feature = "hardware-mock")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_software_indexer_stub() {
        let indexer = SoftwareVectorIndexer;
        let embedding = vec![0.5; 768];
        
        assert!(indexer.index_vector(1, &embedding).is_ok());
        let neighbors = indexer.query_neighbors(&embedding, 5, 0.8).unwrap();
        assert!(neighbors.is_empty()); // Stub returns empty
    }

    #[test]
    fn test_software_compressor_stub() {
        let compressor = SoftwareCompressor;
        let data = "test data";
        
        let compressed = compressor.compress(data).unwrap();
        let decompressed = compressor.decompress(&compressed).unwrap();
        
        assert_eq!(decompressed, data);
    }

    #[test]
    fn test_hardware_detector() {
        let hw = HardwareDetector::detect_accelerator();
        assert!(matches!(hw, AcceleratorType::None));
    }
}
