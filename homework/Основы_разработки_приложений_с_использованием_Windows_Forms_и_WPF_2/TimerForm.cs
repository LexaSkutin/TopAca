using System;
using System.Windows.Forms;

namespace WindowsFormsApp
{
    public partial class TimerForm : Form
    {
        private DateTime startTime;
        private bool isRunning = false;

        public TimerForm()
        {
            InitializeComponent();
            btnStartStop.Click += BtnStartStop_Click;
            btnReset.Click += BtnReset_Click;
        }

        private void BtnStartStop_Click(object sender, EventArgs e)
        {
            if (isRunning)
            {
                timer1.Stop();
                btnStartStop.Text = "Старт";
            }
            else
            {
                startTime = DateTime.Now;
                timer1.Start();
                btnStartStop.Text = "Стоп";
            }
            isRunning = !isRunning;
        }

        private void BtnReset_Click(object sender, EventArgs e)
        {
            timer1.Stop();
            isRunning = false;
            lblTimer.Text = "00:00:00:000";
            btnStartStop.Text = "Старт";
        }

        private void timer1_Tick(object sender, EventArgs e)
        {
            TimeSpan elapsed = DateTime.Now - startTime;
            lblTimer.Text = $"{elapsed.Hours:D2}:{elapsed.Minutes:D2}:{elapsed.Seconds:D2}:{elapsed.Milliseconds:D3}";
        }
    }
}