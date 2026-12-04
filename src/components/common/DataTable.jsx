import React from 'react';
import { formatDate, isDateColumn } from '../../utils/dateFormat';

export const DataTable = ({ columns, data, emptyMessage = 'No records found' }) => {
  return (
    <div className="table-responsive">
      <table className="portal-table portal-table-stacked" role="table">
        <thead role="rowgroup">
          <tr role="row">
            {columns.map((col, idx) => (
              <th role="columnheader" scope="col" key={idx} style={{ textAlign: col.align || 'left', width: col.width }}>
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody role="rowgroup">
          {data && data.length > 0 ? (
            data.map((row, rowIdx) => (
              <tr role="row" key={row.id || rowIdx}>
                {columns.map((col, colIdx) => (
                  <td role="cell" key={colIdx} style={{ textAlign: col.align || 'left' }}>
                    <span className="portal-table-mobile-label" aria-hidden="true">{col.header}</span>
                    <div className="portal-table-value">
                      {col.cell ? col.cell(row) : isDateColumn(col.accessor) ? formatDate(row[col.accessor]) : row[col.accessor]}
                    </div>
                  </td>
                ))}
              </tr>
            ))
          ) : (
            <tr role="row">
              <td role="cell" className="portal-table-empty" colSpan={columns.length} style={{ textAlign: 'center', padding: '2rem', color: '#64748b' }}>
                {emptyMessage}
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
};
