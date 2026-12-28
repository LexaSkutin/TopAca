using System;
using System.Text.RegularExpressions;
using System.Windows.Forms;

namespace WindowsFormsApp
{
    public partial class ValidationForm : Form
    {
        public ValidationForm()
        {
            InitializeComponent();
            btnSubmit.Click += BtnSubmit_Click;
            txtAge.TextChanged += ValidateInputs;
            txtEmail.TextChanged += ValidateInputs;
        }

        private void BtnSubmit_Click(object sender, EventArgs e)
        {
            if (ValidateForm())
            {
                MessageBox.Show("Форма успешно отправлена!", "Успех", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
        }

        private bool ValidateForm()
        {
            bool isValid = true;

            // Validate Age
            if (!int.TryParse(txtAge.Text, out int age) || age < 18)
            {
                lblAgeError.Text = "Возраст должен быть числом ≥ 18";
                isValid = false;
            }
            else
            {
                lblAgeError.Text = "";
            }

            // Validate Email
            string emailPattern = @"^[^@\s]+@[^@\s]+\.[^@\s]+$";
            if (!Regex.IsMatch(txtEmail.Text, emailPattern))
            {
                lblEmailError.Text = "Введите корректный email";
                isValid = false;
            }
            else
            {
                lblEmailError.Text = "";
            }

            return isValid;
        }

        private void ValidateInputs(object sender, EventArgs e)
        {
            btnSubmit.Enabled = !string.IsNullOrEmpty(txtAge.Text) && 
                               !string.IsNullOrEmpty(txtEmail.Text) && 
                               !string.IsNullOrEmpty(txtName.Text);
        }
    }
}