//! logic-blocks crate.
//!

pub mod blocks;
pub mod composer;
pub mod hardware;
pub mod optimizer;
pub mod registry;
pub mod traits;

#[cfg(test)]
mod tests {
    use crate::blocks::math::AddBlock;
    use crate::composer::BlockChain;
    use crate::traits::DataValue;

    #[test]
    fn add_block_chain() {
        let mut chain = BlockChain::new("t");
        chain.push(AddBlock).unwrap();
        let out = chain.execute(&DataValue::Vector(vec![2.0, 3.0])).unwrap();
        assert_eq!(out, DataValue::Number(5.0));
    }
}
