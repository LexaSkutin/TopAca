using System;
using System.Windows.Forms;

namespace WindowsFormsApp
{
    public partial class CalculatorForm : Form
    {
        private double? lastResult = null;

        public CalculatorForm()
        {
            InitializeComponent();
            btnCalculate.Click += BtnCalculate_Click;
            btnClear.Click += BtnClear_Click;
            CheckInputs();
        }

        private void BtnCalculate_Click(object sender, EventArgs e)
        {
            if (!double.TryParse(txtNum1.Text, out double num1) || !double.TryParse(txtNum2.Text, out double num2))
            {
                MessageBox.Show("Пожалуйста, введите корректные числа в оба поля", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }

            if (cmbOperation.Text == "/" && num2 == 0)
            {
                MessageBox.Show("Деление на ноль невозможно", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }

            double result = 0;
            switch (cmbOperation.Text)
            {
                case "+": result = num1 + num2; break;
                case "-": result = num1 - num2; break;
                case "*": result = num1 * num2; break;
                case "/": result = num1 / num2; break;
            }

            lastResult = result;
            lblResult.Text = result.ToString();
        }

        private void BtnClear_Click(object sender, EventArgs e)
        {
            txtNum1.Clear();
            txtNum2.Clear();
            lblResult.Text = "0";
            lastResult = null;
        }

        private void CheckInputs()
        {
            bool hasNum1 = !string.IsNullOrEmpty(txtNum1.Text);
            bool hasNum2 = !string.IsNullOrEmpty(txtNum2.Text);
            bool hasOperation = !string.IsNullOrEmpty(cmbOperation.Text);
            
            btnCalculate.Enabled = hasNum1 && hasNum2 && hasOperation;
            
            if (cmbOperation.Text == "/" && hasNum2)
            {
                btnCalculate.Enabled = double.TryParse(txtNum2.Text, out double num2) && num2 != 0;
            }
        }

        private void Input_Changed(object sender, EventArgs e)
        {
            CheckInputs();
        }
    }
}