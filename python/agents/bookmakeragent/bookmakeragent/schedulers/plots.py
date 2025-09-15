import numpy as np
import matplotlib.pyplot as plt
from bookmakeragent.settings import FOOTBALL_KEY, TENNIS_KEY
from pprint import pprint


def create_plots(data, bookmaker):
    colors = {FOOTBALL_KEY: 'r', TENNIS_KEY: 'b'}
    ind = np.arange(48)
    width = 0.35

    for day in data:
        if len(data[day]) > 0:
            if len(data[day].keys()) == 2:
                create_two_axes_plot(data[day], day, bookmaker, colors, ind, width)
            else:
                create_single_axis_plot(data[day], day, bookmaker, colors, ind, width)


def create_two_axes_plot(data, day, bookmaker, colors, ind, width):
    fig, ax1 = plt.subplots()

    # Main axis
    ax1.bar(ind + 0*width, data[TENNIS_KEY], width, color=colors[TENNIS_KEY])
    ax1.set_ylabel('#Tennis Games', color=colors[TENNIS_KEY])
    for tl in ax1.get_yticklabels():
        tl.set_color(colors[TENNIS_KEY])

    # Plot title and legend
    ax1.set_title('%s games for %s by sport' % (day.upper(), bookmaker.upper()))
    #ax1.legend(tuple(rects), tuple(data.keys()))

    # Secondary axis
    ax2 = ax1.twinx()
    ax2.bar(ind + width, data[FOOTBALL_KEY], width, color=colors[FOOTBALL_KEY])
    ax2.set_ylabel('#Football Games', color=colors[FOOTBALL_KEY])
    for tl in ax2.get_yticklabels():
        tl.set_color(colors[FOOTBALL_KEY])

    # X axis
    ax1.set_xlim([0,len(data[TENNIS_KEY])])
    ax1.set_xticks(ind+width)
    labels = ['%02d' % (half_hour/2) if half_hour % 2 == 0 else '' for half_hour in ind]
    ax1.set_xticklabels(labels)

    plt.grid()
    plt.show()

def create_single_axis_plot(data, day, bookmaker, colors, ind, width):
    labels = ['%02d' % (half_hour/2) if half_hour % 2 == 0 else '' for half_hour in ind]

    fig, ax1 = plt.subplots()
    rects = [ax1.bar(ind + idx*width, data[sport], width, color=colors[sport]) for idx, sport in enumerate(data)]

    ax1.set_ylabel('#Events')
    ax1.set_title('%s games for %s by sport' % (day.upper(), bookmaker.upper()))
    ax1.set_xticks(ind+width)
    ax1.set_xticklabels(labels)
    plt.grid()

    ax1.legend(tuple(rects), tuple(data.keys()))
    plt.show()


if __name__ == "__main__":
    data = {'today': {'Football': [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,4,11,11,17,20,27,29,37,40,56,51,61,57,64,45,56,40,42,30,35,24,26,24,27,21,20,16],
                      'Tennis':   [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5,5,10,11,7,7,4,3,2,2,1,1,3,3,4,4,2,2,0,0,0,0,0,0,0,0,0,0,0,0]}}
    create_plots(data, "Interwetten")