using System;
using System.Windows.Forms;

namespace WindowsFormsApp
{
    public partial class MainForm : Form
    {
        public MainForm()
        {
            InitializeComponent();
            btnCalculator.Click += (s, e) => new CalculatorForm().Show();
            btnValidation.Click += (s, e) => new ValidationForm().Show();
            btnTimer.Click += (s, e) => new TimerForm().Show();
        }
    }
}