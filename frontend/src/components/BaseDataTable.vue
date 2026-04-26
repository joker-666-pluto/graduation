<script setup>
defineProps({
  columns: {
    type: Array,
    default: () => [],
  },
  rows: {
    type: Array,
    default: () => [],
  },
})
</script>

<template>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th v-for="column in columns" :key="column.key">{{ column.label }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(row, rowIndex) in rows" :key="row.id ?? row.name ?? rowIndex">
          <td v-for="column in columns" :key="`${rowIndex}-${column.key}`">
            {{ row[column.key] }}
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.table-wrap {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  min-width: 640px;
}

th,
td {
  padding: 13px 14px;
  border-bottom: 1px solid rgba(226, 232, 240, 0.85);
  text-align: left;
  white-space: nowrap;
}

th {
  color: var(--ink-body);
  font-size: 0.92rem;
}

td {
  color: var(--ink-strong);
}

tbody tr:nth-child(odd) {
  background: var(--surface-soft-alt);
}
</style>
