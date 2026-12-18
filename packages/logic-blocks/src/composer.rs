//! Block chain composition engine with input/output validation.

use crate::traits::{BlockError, DataValue, LogicBlock, Schema};
use std::fmt;

/// A chain of logic blocks executed in order.
pub struct BlockChain {
    pub name: String,
    blocks: Vec<Box<dyn LogicBlock>>,
}

impl BlockChain {
    pub fn new(name: impl Into<String>) -> Self {
        Self {
            name: name.into(),
            blocks: Vec::new(),
        }
    }

    pub fn push<B: LogicBlock + 'static>(&mut self, block: B) -> Result<(), BlockError> {
        if let Some(last) = self.blocks.last() {
            let out = last.output_schema();
            let inp = block.input_schema();
            if !out.compatible_with(&inp) {
                return Err(BlockError::SchemaMismatch(format!(
                    "block '{}' output {:?} incompatible with '{}' input {:?}",
                    last.metadata().name, out, block.metadata().name, inp
                )));
            }
        }
        self.blocks.push(Box::new(block));
        Ok(())
    }

    pub fn len(&self) -> usize {
        self.blocks.len()
    }

    pub fn is_empty(&self) -> bool {
        self.blocks.is_empty()
    }

    pub fn execute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        let mut current = input.clone();
        for block in &self.blocks {
            current = block.compute(&current)?;
        }
        Ok(current)
    }

    pub fn validate(&self) -> Result<(), BlockError> {
        for i in 1..self.blocks.len() {
            let prev_out = self.blocks[i - 1].output_schema();
            let cur_in = self.blocks[i].input_schema();
            if !prev_out.compatible_with(&cur_in) {
                return Err(BlockError::SchemaMismatch(format!(
                    "chain break between block {} and {}",
                    i - 1,
                    i
                )));
            }
        }
        Ok(())
    }

    pub fn block_ids(&self) -> Vec<String> {
        self.blocks.iter().map(|b| b.block_id()).collect()
    }
}

impl fmt::Debug for BlockChain {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "BlockChain({}) [{} blocks]", self.name, self.blocks.len())
    }
}

/// Export a composed chain as a pseudo-code summary.
pub fn export_chain(chain: &BlockChain) -> String {
    let mut out = format!("// Chain: {}\n", chain.name);
    for id in chain.block_ids() {
        out.push_str(&format!("// - {}\n", id));
    }
    out
}
