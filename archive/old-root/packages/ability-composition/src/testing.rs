//! Testing helpers.

pub struct AbilityTest;

impl AbilityTest {
    pub fn new() -> Self { Self }
    pub fn assert_compatible(a_inputs: &[String], b_outputs: &[String]) -> bool {
        a_inputs.iter().any(|i| b_outputs.contains(i)) || a_inputs.is_empty() || b_outputs.is_empty()
    }
}

impl Default for AbilityTest {
    fn default() -> Self { Self::new() }
}
