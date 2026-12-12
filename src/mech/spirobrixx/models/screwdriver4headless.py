#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2023-2026 Stefan Helmert <stefan@entroserv.de>
#
# SPDX-License-Identifier: CERN-OHL-S-2.0


from numba import njit
from fuzzyometry import bodies as bd
from fuzzyometry import threads as thrd
from fuzzyometry import combinations as cmb
import math
import numpy as np
import sys

def convert_params(params):
    par = params
    rs4 = float(par["rs4"])
    ns4 = float(par["ns4"])
    as4 = float(par["as4"])
    rsof = float(par["rsof"])

    rtif = float(par["rtifase"])
    rtof = float(par["rtofase"])
    rhsd = float(par["rhsd"])
    l = float(par["l"])
    dwall = float(par["dwalltool"])
    ah = float(par["ahead"])
    rsdhndl = float(par["rsdhndl"])
    lsdhndl = float(par["lsdhndl"])
    nsdhndl = float(par["nsdhndl"])
    osdhndlfase = float(par["osdhndlfase"])
    isdhndlfase = float(par["isdhndlfase"])
    name = "screwdriver4headless"
    par_tpl = (rsof, rsdhndl, lsdhndl, nsdhndl, osdhndlfase, isdhndlfase, \
               rtof, rtif, rhsd, l, dwall, ah, rs4, ns4, as4)
    return par_tpl, name


@njit
def model_function(p):
    x, y, z, par = p

    rsof, rsdhndl, lsdhndl, nsdhndl, osdhndlfase, isdhndlfase, \
    rtof, rtif, rhsd, l, dwall, ah, rs4, ns4, as4 = par

    shaftc = bd.fz_circle((x,y), rhsd+dwall)
    thndl = thrd.fz_thread((x,y,0.1), rsdhndl, nsdhndl, ah, osdhndlfase)
    thole = thrd.fz_thread((x,y,0.1), rs4, ns4, as4, rsof)
    hole = cmb.fz_and_chamfer(rsof, thole, osdhndlfase-z)
    shaft = cmb.fz_and_chamfer(rsof, shaftc, lsdhndl/2-z, z-l)
    hndl = cmb.fz_and_chamfer(osdhndlfase, thndl, -z, z-lsdhndl)
    body = cmb.fz_or_chamfer(isdhndlfase, shaft, hndl)

    if cmb.fz_and_chamfer(rsof, body, -hole) > 0:
        return False
    return True


