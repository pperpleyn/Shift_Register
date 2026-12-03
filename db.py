"""Tiny PyMySQL helpers. One short-lived connection per call keeps things simple."""
import pymysql
from pymysql.cursors import DictCursor

import config


def connect(with_db=True):
    return pymysql.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME if with_db else None,
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=True,
    )


def query(sql, params=(), one=False):
    """SELECT. Returns a list of dicts, or a single dict/None when one=True."""
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
        if one:
            return rows[0] if rows else None
        return rows
    finally:
        conn.close()


def execute(sql, params=()):
    """UPDATE / DELETE. Returns the number of affected rows."""
    conn = connect()
    try:
        with conn.cursor() as cur:
            return cur.execute(sql, params)
    finally:
        conn.close()


def insert(sql, params=()):
    """INSERT. Returns the new auto-increment id."""
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.lastrowid
    finally:
        conn.close()
