using System;
using System.Windows.Forms;

namespace Calculator
{
    public partial class Form1 : Form
    {
        private double? lastResult = null;

        public Form1()
        {
            InitializeComponent();
            btnCalculate.Click += BtnCalculate_Click;
            btnClear.Click += BtnClear_Click;
            DisableCalculateButton();
        }

        private void BtnCalculate_Click(object sender, EventArgs e)
        {
            if (!double.TryParse(txtNum1.Text, out double num1) || !double.TryParse(txtNum2.Text, out double num2))
            {
                MessageBox.Show("Пожалуйста, введите корректные числа в оба поля", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }

            if (cmbOperation.SelectedItem == null)
            {
                MessageBox.Show("Выберите операцию", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }

            string operation = cmbOperation.SelectedItem.ToString();
            double result = 0;

            try
            {
                switch (operation)
                {
                    case "+":
                        result = num1 + num2;
                        break;
                    case "-":
                        result = num1 - num2;
                        break;
                    case "*":
                        result = num1 * num2;
                        break;
                    case "/":
                        if (num2 == 0)
                        {
                            MessageBox.Show("Деление на ноль невозможно", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
                            return;
                        }
                        result = num1 / num2;
                        break;
                }

                lastResult = result;
                lblResult.Text = result.ToString();
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Произошла ошибка: {ex.Message}", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private void BtnClear_Click(object sender, EventArgs e)
        {
            txtNum1.Text = "";
            txtNum2.Text = "";
            cmbOperation.SelectedIndex = -1;
            lblResult.Text = "";
            lastResult = null;
            DisableCalculateButton();
        }

        private void DisableCalculateButton()
        {
            btnCalculate.Enabled = false;
        }

        private void EnableCalculateButton()
        {
            btnCalculate.Enabled = true;
        }

        private void ValidateInputs()
        {
            if (!string.IsNullOrWhiteSpace(txtNum1.Text) && 
                !string.IsNullOrWhiteSpace(txtNum2.Text) && 
                cmbOperation.SelectedItem != null &&
                (cmbOperation.SelectedItem.ToString() != "/" || txtNum2.Text != "0"))
            {
                EnableCalculateButton();
            }
            else
            {
                DisableCalculateButton();
            }
        }

        private void txtNum1_TextChanged(object sender, EventArgs e)
        {
            ValidateInputs();
        }

        private void txtNum2_TextChanged(object sender, EventArgs e)
        {
            ValidateInputs();
        }

        private void cmbOperation_SelectedIndexChanged(object sender, EventArgs e)
        {
            ValidateInputs();
        }
    }
}