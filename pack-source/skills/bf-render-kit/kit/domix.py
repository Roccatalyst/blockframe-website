"""Runs the film's own mix.py with the kit's sound tools and writes mix.wav.   cd <film>; python3 <kit>/domix.py"""
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.abspath(os.environ.get('FILM') or os.getcwd()); sys.path[:0] = [HERE, FILM]; runpy.run_path(os.path.join(FILM, 'mix.py'), run_name='__main__')
