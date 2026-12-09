import unittest
from decimal import Decimal

from app.fee import calculate_fee

class TestCalculateFee(unittest.TestCase):
  
  def test_free_for_10_dollars(self):
    self.assertEqual(calculate_fee(10), Decimal("2.00"))
    
  def test_free_for_50_dollars(self):
      self.assertEqual(calculate_fee(50), Decimal("2.00"))
      
  def test_free_for_66_67_dollars(self):
      self.assertEqual(calculate_fee(66.67), Decimal("2.00"))
      
  def test_free_for_100_dollars(self):
      self.assertEqual(calculate_fee(100), Decimal("3.00"))
      
  def test_free_for_1000_dollars(self):
      self.assertEqual(calculate_fee(1000), Decimal("30.00"))

if __name__ == "__main__":unittest.main()
