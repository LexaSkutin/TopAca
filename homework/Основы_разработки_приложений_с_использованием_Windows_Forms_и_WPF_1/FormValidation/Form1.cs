using System;
using System.Text.RegularExpressions;
using System.Windows.Forms;

namespace FormValidation
{
    public partial class Form1 : Form
    {
        public Form1()
        {
            InitializeComponent();
            btnSubmit.Click += BtnSubmit_Click;
            txtAge.TextChanged += ValidateForm;
            txtEmail.TextChanged += ValidateForm;
            txtName.TextChanged += ValidateForm;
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
            lblNameError.Text = "";
            lblAgeError.Text = "";
            lblEmailError.Text = "";

            // Name validation
            if (string.IsNullOrWhiteSpace(txtName.Text))
            {
                lblNameError.Text = "Имя обязательно для заполнения";
                isValid = false;
            }

            // Age validation
            if (!int.TryParse(txtAge.Text, out int age) || age < 18)
            {
                lblAgeError.Text = "Возраст должен быть числом не менее 18";
                isValid = false;
            }

            // Email validation
            string emailPattern = @"^[^@\s]+@[^@\s]+\.[^@\s]+$";
            if (string.IsNullOrWhiteSpace(txtEmail.Text) || !Regex.IsMatch(txtEmail.Text, emailPattern))
            {
                lblEmailError.Text = "Введите корректный email";
                isValid = false;
            }

            btnSubmit.Enabled = isValid;
            return isValid;
        }

        private void ValidateForm(object sender, EventArgs e)
        {
            ValidateForm();
        }
    }
}