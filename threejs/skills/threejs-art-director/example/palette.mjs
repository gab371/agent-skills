import { readFileSync, writeFileSync } from 'node:fs'
import { direction } from './studio/looks.js'

const { look, custom } = JSON.parse(readFileSync('art.json', 'utf8'))
writeFileSync('palette.json', JSON.stringify(direction(look, custom), null, 2) + '\n')
