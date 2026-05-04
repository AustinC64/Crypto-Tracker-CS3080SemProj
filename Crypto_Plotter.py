"""
Author: Austin Cuellar
#Description: Live chart for coin price tracking using matplotlib and
coin data from coin_data.py using its depth_chart_live() function
"""

from coin_data import depth_chart_live
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.dates as mdates
import datetime

#Define CryptoPlotter class to handle plotting and updating the charts
class CryptoPlotter:
    #Constrructor to initialize the plotter with coins, titles, max points, and update interval
    def __init__(self, coins, titles, max_points=17280, interval=5000):
        self.coins = coins
        self.titles = titles
        self.max_points = max_points
        self.interval = interval

        #Initialize lists to store time and price data for each coin and line and text objects for the plots
        self.times_all = [[] for _ in coins]
        self.lasts_all = [[] for _ in coins]
        self.lines = []
        self.text_bids = []
        self.text_asks = []

        self.setup_figure()

    #Set up the figure and axes for plotting and initialize line and text objects
    def setup_figure(self):
        self.fig, self.axes = plt.subplots(1, len(self.coins), figsize=(6 * len(self.coins), 5))
        self.fig.subplots_adjust(bottom=0.2, wspace=0.3)

        #Loop through each coin and set up labels and line objects 
        for i, (ax, title) in enumerate(zip(self.axes, self.titles)):
            line, = ax.plot([], [], label='Last Trade', color='blue')
            ax.set_title(title)
            ax.set_ylabel("Price (USD)")
            ax.set_xlabel("Time")
            ax.legend()
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
            self.lines.append(line)

            #Position the bid and ask text on the plot
            left = 0.05 + i * (0.9 / len(self.coins))
            self.text_bids.append(self.fig.text(left, 0.08, 'Best Bid: --', fontsize=9, color='green'))
            self.text_asks.append(self.fig.text(left, 0.03, 'Best Ask: --', fontsize=9, color='red'))

    #Update function to get new data and update the plots
    def update(self, frame):
        for i, coin in enumerate(self.coins):
            #call the depth_chart_live function from coin_data.py 
            data = depth_chart_live(coin)

            #Append the current time and last price to the respective lists 
            self.times_all[i].append(datetime.datetime.now())
            self.lasts_all[i].append(data[2])

            #Limit the number of points on the plot 
            if len(self.times_all[i]) > self.max_points:
                self.times_all[i].pop(0)
                self.lasts_all[i].pop(0)

            #Update the line data and text for bids and asks
            self.lines[i].set_data(self.times_all[i], self.lasts_all[i])
            self.text_bids[i].set_text(f'Best Bid: ${data[0]:,.2f}')
            self.text_asks[i].set_text(f'Best Ask: ${data[1]:,.2f}')

            #Rescale the axes
            self.axes[i].relim()
            self.axes[i].autoscale_view()

    #Display plot with animation
    def show(self):
        self.ani = animation.FuncAnimation(self.fig, self.update, interval=self.interval, cache_frame_data=False)
        plt.show()


if __name__ == "__main__":
    plotter = CryptoPlotter(
        coins=['btc', 'eth', 'xrp'],
        titles=['Bitcoin (BTC)', 'Ethereum (ETH)', 'XRP']
    )
    plotter.show()
